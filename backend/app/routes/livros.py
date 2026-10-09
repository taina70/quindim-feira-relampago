from flask import Blueprint, jsonify
from app.core.db import get_db

livros_bp = Blueprint("livros", __name__)

@livros_bp.route("", methods=["GET"])
def listar_livros():
    db = get_db()
    livros = list(db.livros.find({}, {"_id": 0})) # Oculta o _id do Mongo
    return jsonify({"livros": livros}), 200