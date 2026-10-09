from flask import Blueprint, jsonify, request
from pydantic import ValidationError
from app.schemas.livros import CriarReservaSchema
from app.services.reserva_service import criar_reserva

reservas_bp = Blueprint("reservas", __name__, url_prefix="/api/reservas")


@reservas_bp.route("", methods=["POST"])
def post_reserva():
    data = request.get_json() or {}

    try:
        payload = CriarReservaSchema(**data)
    except ValidationError as err:
        return jsonify({"erro": "Dados inválidos", "detalhes": err.errors()}), 422

    resultado = criar_reserva(
        livro_sku=payload.livro_sku,
        quantidade=payload.quantidade,
        usuario_id=payload.usuario_id,
    )

    if "erro" in resultado:
        return jsonify({"erro": resultado["erro"]}), resultado["status_code"]

    return jsonify(resultado["reserva"]), resultado["status_code"]