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

def test_healthcheck(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_admin_reset_sucesso(client, db):
    headers = {"x-Admin-Token": "segredo-admin-exemplo"}
    response = client.post("/v1/admin/reset", headers=headers)
    
    assert response.status_code == 204

    livros = list(db.livros.find({}))
    assert len(livros) == 5


def test_admin_reset_nao_autorizado(client):
    response = client.post("/v1/admin/reset")
    assert response.status_code == 401
