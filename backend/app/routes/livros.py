from flask import Blueprint, jsonify
from app.core.db import get_db
from app.services.reserva_service import processar_expiracoes

livros_bp = Blueprint("livros", __name__)

@livros_bp.route("", methods=["GET"])
def listar_livros():
    processar_expiracoes()

    db = get_db()
    livros = list(db.livros.find({}, {"_id": 0}))
    return jsonify({"livros": livros}), 200