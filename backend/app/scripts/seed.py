from app.core.db import get_db, setup_indexes

def seed_database():
    db = get_db()
    setup_indexes()

    db.livros.delete_many({})

    livros_iniciais = [
        {
            "sku": "LIV001",
            "titulo": "O Pequeno Príncipe",
            "autor": "Antoine de Saint-Exupéry",
            "preco_centavos": 2990,
            "estoque": 10,
            "imagem_url": "https://via.placeholder.com/150"
        },
        {
            "sku": "LIV002",
            "titulo": "Capitães da Areia",
            "autor": "Jorge Amado",
            "preco_centavos": 3990,
            "estoque": 5,
            "imagem_url": "https://via.placeholder.com/150"
        },
        {
            "sku": "LIV003",
            "titulo": "Dom Casmurro",
            "autor": "Machado de Assis",
            "preco_centavos": 2490,
            "estoque": 2,
            "imagem_url": "https://via.placeholder.com/150"
        }
    ]

    for livro in livros_iniciais:
        livro["disponivel"] = livro["estoque"]

    db.livros.insert_many(livros_iniciais)
    print("Database seeded com sucesso com 3 livros de teste!")

if __name__ == "__main__":
    seed_database()