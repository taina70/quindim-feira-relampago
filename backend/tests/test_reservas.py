import pytest
from app.core.db import get_db

from app.main import create_app
@pytest.fixture

def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
    })
    yield app

@pytest.fixture
def client(app):
    return app.test_client()

def test_listar_livros(client):
    """Garante que a rota GET /v1/livros retorna a lista de livros"""

    response = client.get('/v1/livros')
    assert response.status_code == 200
    data = response.get_json()

    assert "livros" in data
    assert isinstance(data["livros"], list)

def test_reserva_sucesso(client):
    """Garante que uma reserva com estoque suficiente retorna 201"""
    payload = {
        "cliente_id": "user_test",
        "itens": [{"sku": "QND-001", "quantidade": 1}]
    }
    response = client.post('/v1/reservas', json=payload)
    assert response.status_code == 201

    data = response.get_json()
    assert data["cliente_id"] == "user_test"
    assert "id" in data

def test_reserva_estoque_insuficiente(client):
    """Garante que tentar reservar mais do que o disponivel retorna 400"""
    payload = {
        "cliente_id": "user_test",
        "itens": [
            {"sku": "QND-001", "quantidade": 3}
        ]
    }

    client.post('/v1/reservas', json=payload)
    client.post('/v1/reservas', json=payload)
    client.post('/v1/reservas', json=payload)

    response = client.post('/v1/reservas', json=payload)
    assert response.status_code == 400
    data = response.get_json()
    assert data["erro"]["codigo"] == "estoque_insuficiente"

