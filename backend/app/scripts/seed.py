from app.core.db import get_db, setup_indexes

SEED_LIVROS = [
    {
        "sku": "QND-001",
        "titulo": "O Jardim de Dentro",
        "preco_centavos": 3990,
        "estoque": 10,
        "disponivel": 10,
    },
    {
        "sku": "QND-002",
        "titulo": "Bicho-Palavra",
        "preco_centavos": 2990,
        "estoque": 10,
        "disponivel": 10,
    },
    {
        "sku": "QND-003",
        "titulo": "A Casa que Anda",
        "preco_centavos": 1995,
        "estoque": 10,
        "disponivel": 10,
    },
    {
        "sku": "QND-004",
        "titulo": "Kit Primeira Leitura",
        "preco_centavos": 8990,
        "estoque": 3,
        "disponivel": 3,
    },
    {
        "sku": "QND-005",
        "titulo": "A Lua no Bolso edição numerada",
        "preco_centavos": 12900,
        "estoque": 1,
        "disponivel": 1,
    },
]


def seed_database():
    db = get_db()
    setup_indexes()

    db.livros.delete_many({})

    livros_para_inserir = [livro.copy() for livro in SEED_LIVROS]
    for livro in livros_para_inserir:
        livro["disponivel"] = livro["estoque"]

    db.livros.insert_many(livros_para_inserir)
    print("Database seeded com sucesso com os livros oficiais!")


if __name__ == "__main__":
    seed_database()