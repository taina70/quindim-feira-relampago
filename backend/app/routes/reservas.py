from flask import Blueprint, jsonify, request
from pydantic import ValidationError
from app.schemas.livros import CriarReservaSchema, FinalizarReservaSchema
from app.services.reserva_service import criar_reserva, finalizar_reserva, obter_reserva_por_id, listar_todas_reservas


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

@reservas_bp.route("", methods=["GET"])
def get_todas_reservas():
    resultado = listar_todas_reservas()
    return jsonify(resultado["reservas"]), resultado["status_code"]


@reservas_bp.route("/<reserva_id>", methods=["GET"])
def get_reserva(reserva_id):
    resultado = obter_reserva_por_id(reserva_id)

    if "erro" in resultado:
        return jsonify({"erro": resultado["erro"]}), resultado["status_code"]

    return jsonify(resultado["reserva"]), resultado["status_code"]

@reservas_bp.route("/finalizar", methods=["POST"])
def post_finalizar_reserva():
    data = request.get_json() or {}

    try:
        payload = FinalizarReservaSchema(**data)
    except ValidationError as err:
        return jsonify({"erro": "Dados inválidos", "detalhes": err.errors()}), 422

    resultado = finalizar_reserva(
        reserva_id=payload.reserva_id, usuario_id=payload.usuario_id
    )

    if "erro" in resultado:
        return jsonify({"erro": resultado["erro"]}), resultado["status_code"]

    return jsonify(resultado["reserva"]), resultado["status_code"]
