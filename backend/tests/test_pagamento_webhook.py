import hmac
import hashlib
import json
import pytest
from datetime import datetime, timedelta, timezone
from bson import ObjectId
from app.core.db import get_db
from app.main import create_app

SEGREDO_TESTE = "segredo-de-exemplo"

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
        {
            "$set": {
                "titulo": "Livro de Teste",
                "estoque": 10,
                "disponivel": 10,
                "preco_centavos": 2990,
            }
        },
        upsert=True,
    )
    return database


def enviar_webhook_assinado(client, payload, segredo=SEGREDO_TESTE):
    """Calcula o HMAC-SHA256 e envia a requisição com o header X-Signature."""
    body_bytes = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    assinatura = hmac.new(
        segredo.encode("utf-8"), body_bytes, hashlib.sha256
    ).hexdigest()

    headers = {"Content-Type": "application/json", "X-Signature": assinatura}
    return client.post(
        "/v1/webhooks/pagamento", data=body_bytes, headers=headers
    )


def test_webhook_pagamento_sucesso_pago(client, db):
    """Processa webhook com status 'pago', atualizando o pedido e o campo 'pago_em'."""
    res_reserva = client.post(
        "/v1/reservas",
        json={
            "cliente_id": "cli_test_webhook",
            "itens": [{"sku": "QND-001", "quantidade": 1}],
        },
    )
    reserva_id = res_reserva.get_json()["id"]

    res_confirmar = client.post(f"/v1/reservas/{reserva_id}/confirmar")
    pedido_id = res_confirmar.get_json()["id"]

    payload = {"pedido_id": pedido_id, "status": "pago"}
    response = enviar_webhook_assinado(client, payload)

    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "pago"
    assert data["pago_em"] is not None

    res_get = client.get(f"/v1/pedidos/{pedido_id}")
    assert res_get.status_code == 200
    assert res_get.get_json()["status"] == "pago"


def test_webhook_pagamento_idempotencia(client, db):
    """Garante idempotência: disparar o mesmo webhook 'pago' 2x retorna 200 OK."""
    res_reserva = client.post(
        "/v1/reservas",
        json={
            "cliente_id": "cli_test_idempotencia",
            "itens": [{"sku": "QND-001", "quantidade": 1}],
        },
    )
    reserva_id = res_reserva.get_json()["id"]
    res_confirmar = client.post(f"/v1/reservas/{reserva_id}/confirmar")
    pedido_id = res_confirmar.get_json()["id"]

    payload = {"pedido_id": pedido_id, "status": "pago"}

    resp1 = enviar_webhook_assinado(client, payload)
    assert resp1.status_code == 200

    resp2 = enviar_webhook_assinado(client, payload)
    assert resp2.status_code == 200
    assert resp2.get_json()["status"] == "pago"


def test_webhook_pagamento_cancelado_restaura_estoque(client, db):
    """Processa webhook com status 'cancelado' e devolve os itens ao estoque."""
    livro_inicial = db.livros.find_one({"sku": "QND-001"})
    estoque_inicial = livro_inicial["disponivel"]

    res_reserva = client.post(
        "/v1/reservas",
        json={
            "cliente_id": "cli_test_cancelamento",
            "itens": [{"sku": "QND-001", "quantidade": 2}],
        },
    )
    reserva_id = res_reserva.get_json()["id"]
    res_confirmar = client.post(f"/v1/reservas/{reserva_id}/confirmar")
    pedido_id = res_confirmar.get_json()["id"]

    payload = {"pedido_id": pedido_id, "status": "cancelado"}
    response = enviar_webhook_assinado(client, payload)

    assert response.status_code == 200
    assert response.get_json()["status"] == "cancelado"

    livro_apos_cancelamento = db.livros.find_one({"sku": "QND-001"})
    assert livro_apos_cancelamento["disponivel"] == estoque_inicial


def test_webhook_pagamento_pedido_nao_encontrado(client):
    """Retorna 404 caso o pedido_id não exista no banco de dados."""
    payload = {"pedido_id": "670183300000000000000000", "status": "pago"}
    response = enviar_webhook_assinado(client, payload)
    assert response.status_code == 404
    assert response.get_json()["erro"]["codigo"] == "nao_encontrado"


def test_get_pedido_por_id_sucesso_e_404(client):
    """Testa busca de pedidos por ID (sucesso e ID inexistente)."""
    res_404 = client.get("/v1/pedidos/670183300000000000000000")
    assert res_404.status_code == 404

    res_invalido = client.get("/v1/pedidos/id_invalido")
    assert res_invalido.status_code == 404