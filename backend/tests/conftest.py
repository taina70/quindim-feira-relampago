import pytest
import os

os.environ["MONGO_DB_NAME"] = "quindim_test"

from app.main import create_app
from app.core.db import get_db

@pytest.fixture
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "MONGO_DB_NAME": "quindim_test"
    })
    yield app

@pytest.fixture(autouse=True)
def setup_banco_teste(app):
    """
    Limpa e popula APENAS o banco de testes (flash_sale_test)
    sem tocar no banco do Postman.
    """
    with app.app_context():
        db = get_db()
        db.reservas.delete_many({})
        db.livros.delete_many({})
        
        db.livros.insert_many([
            {
                "sku": "QND-001",
                "titulo": "Livro Teste 1",
                "autor": "Autor Teste",
                "preco_centavos": 2990,
                "estoque": 10,
                "disponivel": 10
            },
            {
                "sku": "QND-002",
                "titulo": "Livro Teste 2",
                "autor": "Autor Teste",
                "preco_centavos": 3990,
                "estoque": 10,
                "disponivel": 10
            }
        ])
        yield
        db.reservas.delete_many({})
        db.pedidos.delete_many({})     
        db.eventos.delete_many({}) 
        db.livros.delete_many({})