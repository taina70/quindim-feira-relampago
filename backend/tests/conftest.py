import pytest
from app.core.db import get_db

@pytest.fixture(autouse=True)
def setup_banco_teste():
    """Limpa e popula o banco de dados antes de CADA teste"""
    db = get_db()
    db.reservas.delete_many({})
    db.livros.delete_many({})
    
    db.livros.insert_many([
        {
            "sku": "LIV001",
            "titulo": "Livro Teste 1",
            "autor": "Autor Teste",
            "preco": 2990,
            "estoque": 10,
            "disponivel": 10
        },
        {
            "sku": "QND-001",
            "titulo": "Livro Teste 2",
            "autor": "Autor Teste",
            "preco": 3990,
            "estoque": 10,
            "disponivel": 10
        }
    ])
    yield
    db.reservas.delete_many({})
    db.livros.delete_many({})