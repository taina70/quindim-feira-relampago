from flask import Blueprint, jsonify
from app.core.db import get_db

livros_bp = Blueprint("livros", __name__, url_prefix="/api/livros")


@livros_bp.route("", methods=["GET"])
def listar_livros():
    db = get_db()
    livros = list(db.livros.find({}, {"_id": 0}))
    return jsonify(livros), 200