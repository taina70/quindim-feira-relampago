import os


class Config:
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/quindim")
    RESERVA_TTL_SEGUNDOS = int(os.getenv("RESERVA_TTL_SEGUNDOS", 900))


