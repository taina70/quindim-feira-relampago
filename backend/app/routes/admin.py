import os
from flask import Blueprint, request, jsonify
from app.core.db import get_db
from app.scripts.seed import SEED_LIVROS

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/v1/admin/reset", methods=["POST"])
def reset_banco():
    """
    Apaga reservas, pedidos e eventos, e restaura o catálogo do seed.
    Responde 204 No Content.
    """
    admin_token_esperado = os.getenv("ADMIN_TOKEN", "segredo-admin-exemplo")
    token_recebido = request.headers.get("x-Admin-Token") or request.headers.get("X-Admin-Token")

    if not token_recebido or token_recebido != admin_token_esperado:
        return jsonify({
            "erro": {
                "codigo": "nao_autorizado",
                "mensagem": "Token de admin inválido ou ausente.",
                "detalhes": {}
            }
        }), 401

    db = get_db()

    db.reservas.delete_many({})
    db.pedidos.delete_many({})
    db.eventos.delete_many({})

    db.livros.delete_many({})
    db.livros.insert_many([livro.copy() for livro in SEED_LIVROS])

    return "", 204


@admin_bp.route("/healthz", methods=["GET"])
def health_check():
    """
    Responde 200 com {"status": "ok"} quando a API fala com o MongoDB.
    """
    try:
        db = get_db()
        db.command("ping")
        return jsonify({"status": "ok"}), 200
    except Exception:
        return jsonify({
            "erro": {
                "codigo": "erro_interno",
                "mensagem": "Falha de conexão com o banco de dados.",
                "detalhes": {}
            }
        }), 500