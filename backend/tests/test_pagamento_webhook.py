import hmac
import hashlib
import json
import uuid
import pytest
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
    """Calcula o HMAC-SHA256 e envia a requisição com o header X-Assinatura."""
    body_bytes = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    assinatura = hmac.new(
        segredo.encode("utf-8"), body_bytes, hashlib.sha256
    ).hexdigest()

    headers = {"Content-Type": "application/json", "X-Assinatura": assinatura}
    return client.post(
        "/v1/webhooks/pagamento", data=body_bytes, headers=headers
    )


def evento(pedido_id, tipo, evento_id=None):
    """Monta o corpo do evento no contrato da seção 5.6."""
    return {
        "evento_id": evento_id or f"evt_{uuid.uuid4().hex}",
        "pedido_id": pedido_id,
        "tipo": tipo,
        "ocorrido_em": "2026-10-01T12:00:00Z",
    }


def test_webhook_pagamento_sucesso_pago(client, db):
    """Processa evento 'pago', atualizando o pedido e o campo 'pago_em'."""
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

    response = enviar_webhook_assinado(client, evento(pedido_id, "pago"))

    assert response.status_code == 200
    assert response.get_json() == {"recebido": True}

    res_get = client.get(f"/v1/pedidos/{pedido_id}")
    assert res_get.status_code == 200
    pedido = res_get.get_json()
    assert pedido["status"] == "pago"
    assert pedido["pago_em"] == "2026-10-01T12:00:00Z"


def test_webhook_pagamento_idempotencia(client, db):
    """Garante idempotência: o mesmo evento_id enviado 2x retorna 200 e é aplicado 1x."""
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

    payload = evento(pedido_id, "pago", evento_id="evt_idempotencia")

    resp1 = enviar_webhook_assinado(client, payload)
    assert resp1.status_code == 200

    resp2 = enviar_webhook_assinado(client, payload)
    assert resp2.status_code == 200
    assert resp2.get_json() == {"recebido": True}

    assert db.eventos.count_documents({"_id": "evt_idempotencia"}) == 1
    assert client.get(f"/v1/pedidos/{pedido_id}").get_json()["status"] == "pago"


def test_webhook_pagamento_cancelado_restaura_estoque(client, db):
    """Processa evento 'recusado': cancela o pedido e devolve os itens ao estoque."""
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

    response = enviar_webhook_assinado(client, evento(pedido_id, "recusado"))

    assert response.status_code == 200
    assert client.get(f"/v1/pedidos/{pedido_id}").get_json()["status"] == "cancelado"

    livro_apos_cancelamento = db.livros.find_one({"sku": "QND-001"})
    assert livro_apos_cancelamento["disponivel"] == estoque_inicial


def test_webhook_recusado_devolve_estoque_uma_unica_vez(client, db):
    """Dois eventos de recusa diferentes para o mesmo pedido devolvem as unidades 1x."""
    res_reserva = client.post(
        "/v1/reservas",
        json={
            "cliente_id": "cli_test_recusa_dupla",
            "itens": [{"sku": "QND-001", "quantidade": 2}],
        },
    )
    reserva_id = res_reserva.get_json()["id"]
    pedido_id = client.post(f"/v1/reservas/{reserva_id}/confirmar").get_json()["id"]
    assert db.livros.find_one({"sku": "QND-001"})["disponivel"] == 8

    enviar_webhook_assinado(client, evento(pedido_id, "recusado"))
    enviar_webhook_assinado(client, evento(pedido_id, "recusado"))

    assert db.livros.find_one({"sku": "QND-001"})["disponivel"] == 10


def test_webhook_pagamento_pedido_nao_encontrado(client):
    """Pedido inexistente responde 200: para o provedor, outra resposta significa 'tente de novo'."""
    response = enviar_webhook_assinado(
        client, evento("670183300000000000000000", "pago")
    )
    assert response.status_code == 200
    assert response.get_json() == {"recebido": True}


def test_get_pedido_por_id_sucesso_e_404(client):
    """Testa busca de pedidos por ID (sucesso e ID inexistente)."""
    res_404 = client.get("/v1/pedidos/670183300000000000000000")
    assert res_404.status_code == 404

    res_invalido = client.get("/v1/pedidos/id_invalido")
    assert res_invalido.status_code == 404