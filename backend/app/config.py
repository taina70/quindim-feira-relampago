import os

class Config:
    PORT = int(os.getenv("PORT", 8000))
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongodb:27017/quindim")
    RESERVA_TTL_SEGUNDOS = int(os.getenv("RESERVA_TTL_SEGUNDOS", 900))
    MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "quindim")
