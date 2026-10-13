import os
from pymongo import MongoClient
from flask import current_app
from app.config import Config

_client = None

def get_client():
    global _client
    if _client is None:
        _client = MongoClient(Config.MONGO_URI)
    return _client

def get_db():
    client = get_client()
    
    try:
        if current_app and "MONGO_DB_NAME" in current_app.config:
            return client[current_app.config["MONGO_DB_NAME"]]
    except RuntimeError:
        pass

    db_name = os.getenv("MONGO_DB_NAME")
    if db_name:
        return client[db_name]

    return client.get_database()