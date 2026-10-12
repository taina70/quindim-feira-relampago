from datetime import datetime, timedelta, timezone
from bson import ObjectId
import pytest
from app.core.db import get_db
from app.main import create_app


@pytest.fixture
def app():
    app = create_app()
    app.config.update({"TESTING": True})
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db(app):
    database = get_db()
    database.livros.update_one(
        {"sku": "QND-001"},
        {"$set": {"titulo": "Livro de Teste", "estoque": 10, "disponivel": 10, "preco_centavos": 2990}},
        upsert=True
    )
    return database


def test_criar_reserva_com_sucesso(client, db):
    livro_inicial = db.livros.find_one({"sku": "QND-001"})
    disponivel_inicial = livro_inicial["disponivel"]

    payload = {
        "cliente_id": "cli_teste_fluxo",
        "itens": [{"sku": "QND-001", "quantidade": 2}]
    }

    response = client.post("/v1/reservas", json=payload)
    assert response.status_code == 201

    dados = response.get_json()
    assert dados["status"] == "ativa"
    assert "expira_em" in dados

    livro_apos = db.livros.find_one({"sku": "QND-001"})
    assert livro_apos["disponivel"] == disponivel_inicial - 2


def test_confirmar_reserva_dentro_do_prazo(client, db):
    agora_utc = datetime.now(timezone.utc)
    reserva_valida = {
        "cliente_id": "cli_teste_confirmacao",
        "status": "ativa",
        "itens": [{"sku": "QND-001", "quantidade": 1, "preco_centavos": 2990}],
        "criado_em": agora_utc,
        "expira_em": agora_utc + timedelta(minutes=15),
    }

    reserva_id = str(db.reservas.insert_one(reserva_valida).inserted_id)

    response = client.post(f"/v1/reservas/{reserva_id}/confirmar")
    assert response.status_code in [200, 201, 204]

    reserva_db = db.reservas.find_one({"_id": ObjectId(reserva_id)})
    assert reserva_db["status"] == "confirmada"


def test_expiracao_devolve_estoque(client, db):
    agora_utc = datetime.now(timezone.utc)

    db.livros.update_one(
        {"sku": "QND-001"},
        {"$set": {"estoque": 10, "disponivel": 8}}
    )

    expira_passado = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(minutes=5)
    criado_passado = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(minutes=20)

    reserva_expirada = {
        "cliente_id": "cli_teste_expiracao",
        "status": "ativa",
        "itens": [{"sku": "QND-001", "quantidade": 2, "preco_centavos": 2990}],
        "criado_em": criado_passado,
        "expira_em": expira_passado,
    }

    reserva_id = db.reservas.insert_one(reserva_expirada).inserted_id

    client.get("/v1/reservas")
    client.get("/v1/livros")

    livro_depois = db.livros.find_one({"sku": "QND-001"})
    assert livro_depois["disponivel"] == livro_depois["estoque"]

    reserva_db = db.reservas.find_one({"_id": reserva_id})
    assert reserva_db["status"] == "expirada"


def test_confirmar_reserva_expirada_retorna_410(client, db):
    agora_utc = datetime.now(timezone.utc)

    reserva_expirada = {
        "cliente_id": "cli_teste_confirmar_expirada",
        "status": "ativa",
        "itens": [{"sku": "QND-001", "quantidade": 1, "preco_centavos": 2990}],
        "criado_em": agora_utc - timedelta(minutes=20),
        "expira_em": agora_utc - timedelta(minutes=5),
    }

    db.livros.update_one({"sku": "QND-001"}, {"$inc": {"disponivel": -1}})
    reserva_id = str(db.reservas.insert_one(reserva_expirada).inserted_id)

    response = client.post(f"/v1/reservas/{reserva_id}/confirmar")

    assert response.status_code == 410
    json_data = response.get_json()
    assert json_data["erro"]["codigo"] == "reserva_expirada"
    assert "mensagem" in json_data["erro"]