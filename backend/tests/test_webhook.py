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
    # Garante a existência do livro no acervo para permitir a criação das reservas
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
    """Auxiliar para minificar o JSON, calcular a assinatura HMAC e enviar a requisição."""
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
    """Testa o processamento bem-sucedido de pagamento via webhook."""
    # 1. Cria a reserva
    res_reserva = client.post(
        "/v1/reservas",
        json={
            "cliente_id": "cli_test_webhook",
            "itens": [{"sku": "QND-001", "quantidade": 1}],
        },
    )
    reserva_id = res_reserva.get_json()["id"]

    # 2. Confirma a reserva e gera o pedido real no banco
    res_confirmar = client.post(f"/v1/reservas/{reserva_id}/confirmar")
    pedido_id = res_confirmar.get_json()["id"]

    # 3. Dispara o webhook para o pedido criado
    response = enviar_webhook_assinado(client, evento(pedido_id, "pago"))

    # 4. Asserções
    assert response.status_code == 200
    assert response.get_json() == {"recebido": True}

    # 5. Verifica se a consulta do pedido reflete a alteração no banco
    res_get = client.get(f"/v1/pedidos/{pedido_id}")
    assert res_get.status_code == 200
    assert res_get.get_json()["status"] == "pago"
    assert res_get.get_json()["pago_em"] is not None


def test_webhook_pagamento_idempotencia(client, db):
    """Garante que disparar o mesmo evento 'pago' duas vezes mantém a resposta 200 OK sem erros."""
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

    payload = evento(pedido_id, "pago", evento_id="evt_idempotencia_2")

    resp1 = enviar_webhook_assinado(client, payload)
    assert resp1.status_code == 200

    resp2 = enviar_webhook_assinado(client, payload)
    assert resp2.status_code == 200
    assert client.get(f"/v1/pedidos/{pedido_id}").get_json()["status"] == "pago"


def test_webhook_pagamento_cancelado_restaura_estoque(client, db):
    """Garante que o evento 'recusado' cancela o pedido e restaura a quantidade disponível do livro."""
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


def test_webhook_pagamento_pedido_nao_encontrado(client):
    """Pedido inexistente responde 200 (o provedor não deve tentar de novo)."""
    response = enviar_webhook_assinado(
        client, evento("670183300000000000000000", "pago")
    )
    assert response.status_code == 200
    assert response.get_json() == {"recebido": True}


def test_webhook_assinatura_invalida_retorna_401(client, db):
    """Assinatura errada: 401 e nada é processado."""
    res_reserva = client.post(
        "/v1/reservas",
        json={
            "cliente_id": "cli_test_assinatura",
            "itens": [{"sku": "QND-001", "quantidade": 1}],
        },
    )
    reserva_id = res_reserva.get_json()["id"]
    pedido_id = client.post(f"/v1/reservas/{reserva_id}/confirmar").get_json()["id"]

    response = enviar_webhook_assinado(
        client, evento(pedido_id, "pago"), segredo="segredo-errado"
    )

    assert response.status_code == 401
    assert response.get_json()["erro"]["codigo"] == "nao_autorizado"
    pedido = client.get(f"/v1/pedidos/{pedido_id}").get_json()
    assert pedido["status"] == "aguardando_pagamento"


def test_get_pedido_por_id_sucesso_e_404(client):
    """Testa a busca direta de pedidos por ID."""
    res_404 = client.get("/v1/pedidos/670183300000000000000000")
    assert res_404.status_code == 404

    res_invalido = client.get("/v1/pedidos/id_invalido")
    assert res_invalido.status_code == 404


def test_confirmar_reserva_duas_vezes_retorna_mesmo_pedido(client, db):
    """Confirmar a mesma reserva duas vezes não deve criar pedidos duplicados."""
    res_reserva = client.post(
        "/v1/reservas",
        json={
            "cliente_id": "cli_test_confirmacao_idempotente",
            "itens": [{"sku": "QND-001", "quantidade": 1}],
        },
    )
    assert res_reserva.status_code == 201
    reserva_id = res_reserva.get_json()["id"]

    primeira = client.post(f"/v1/reservas/{reserva_id}/confirmar")
    segunda = client.post(f"/v1/reservas/{reserva_id}/confirmar")

    assert primeira.status_code == 201
    assert segunda.status_code == 200
    assert primeira.get_json()["id"] == segunda.get_json()["id"]

    quantidade_pedidos = db.pedidos.count_documents(
        {"reserva_id": reserva_id}
    )
    assert quantidade_pedidos == 1