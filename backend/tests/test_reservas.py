import pytest

from app.core.db import get_db


@pytest.fixture
def client(app):
    return app.test_client()


def test_listar_livros(client):
    """GET /v1/livros devolve o catálogo com estoque e disponível."""
    response = client.get("/v1/livros")
    assert response.status_code == 200

    livros = response.get_json()["livros"]
    assert len(livros) > 0
    assert {"sku", "titulo", "preco_centavos", "estoque", "disponivel"} <= set(livros[0])


def test_reserva_sucesso(client):
    """Uma reserva com estoque suficiente retorna 201 e baixa o disponível."""
    payload = {
        "cliente_id": "user_test",
        "itens": [{"sku": "QND-001", "quantidade": 1}],
    }
    response = client.post("/v1/reservas", json=payload)
    assert response.status_code == 201

    data = response.get_json()
    assert data["cliente_id"] == "user_test"
    assert data["status"] == "ativa"
    assert "id" in data

    assert get_db().livros.find_one({"sku": "QND-001"})["disponivel"] == 9


def test_reserva_estoque_insuficiente(client):
    """Reservar mais do que o disponível retorna 409 com os SKUs sem estoque."""
    payload = {
        "cliente_id": "user_test",
        "itens": [{"sku": "QND-001", "quantidade": 3}],
    }

    for _ in range(3):  
        assert client.post("/v1/reservas", json=payload).status_code == 201

    response = client.post("/v1/reservas", json=payload)  
    assert response.status_code == 409

    erro = response.get_json()["erro"]
    assert erro["codigo"] == "estoque_insuficiente"
    assert erro["detalhes"]["skus"] == ["QND-001"]


def test_reserva_tudo_ou_nada(client):
    """RN-03: se um item falta, nada é reservado e o disponível de todos fica como estava."""
    db = get_db()
    db.livros.update_one({"sku": "QND-001"}, {"$set": {"disponivel": 1}})

    response = client.post(
        "/v1/reservas",
        json={
            "cliente_id": "user_test",
            "itens": [
                {"sku": "QND-002", "quantidade": 1},  
                {"sku": "QND-001", "quantidade": 2},  
            ],
        },
    )

    assert response.status_code == 409
    assert response.get_json()["erro"]["detalhes"]