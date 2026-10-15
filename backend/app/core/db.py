
import os

from pymongo import MongoClient

MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://localhost:27017/quindim",
)

client = MongoClient(MONGO_URI)

MONGO_DB_NAME = os.getenv("MONGO_DB_NAME")

if MONGO_DB_NAME:
    db = client[MONGO_DB_NAME]
else:
    db = client.get_default_database()


def get_db():
    return db


def setup_indexes():
    """Configura índices do MongoDB para busca rápida e unicidade."""
    db.livros.create_index("sku", unique=True)
    db.reservas.create_index("cliente_id")
    db.reservas.create_index([("status", 1), ("expira_em", 1)])
    db.pedidos.create_index("reserva_id", unique=True)

