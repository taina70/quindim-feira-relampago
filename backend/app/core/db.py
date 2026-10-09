import os
from pymongo import MongoClient

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/quindim")

client = MongoClient(MONGO_URI)
db = client.get_database()

def get_db():
    return db

def setup_indexes():
    """Configura índices do MongoDB (TTL para expiração de reservas e buscas)."""
    
    db.reservas.create_index("criado_em", expireAfterSeconds=900)

    db.livros.create_index("sku", unique=True)