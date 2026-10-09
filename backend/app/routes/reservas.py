from flask import Blueprint, jsonify, request
from pydantic import ValidationError
from app.core.errors import resposta_erro
from app.schemas.livros import CriarReservaSchema, FinalizarReservaSchema
from app.services.reserva_service import criar_reserva, finalizar_reserva, obter_reserva_por_id, listar_todas_reservas


reservas_bp = Blueprint("reservas", __name__)

@reservas_bp.route("", methods=["POST"])
def post_reserva():
    data = request.get_json() or {}

    try:
        payload = CriarReservaSchema(**data)
    except ValidationError as err:
        return resposta_erro(
            codigo="requisicao_invalida",
            mensagem="Corpo ou parâmetros fora do contrato.",
            status_code=400,
            detalhes={"erros": err.errors()},
        )

    res, status_code = criar_reserva(
        livro_sku=payload.livro_sku,
        quantidade=payload.quantidade,
        usuario_id=payload.usuario_id,
    )

    return jsonify(res), status_code

@reservas_bp.route("", methods=["GET"])
def get_todas():
    res, status_code = listar_todas_reservas()
    return jsonify(res), status_code



@reservas_bp.route("/<reserva_id>", methods=["GET"])
def get_reserva(reserva_id):
    res, status_code = obter_reserva_por_id(reserva_id)
    return jsonify(res), status_code


@reservas_bp.route("/finalizar", methods=["POST"])
def post_finalizar_reserva():
    data = request.get_json() or {}

    try:
        payload = FinalizarReservaSchema(**data)
    except ValidationError as err:
        return resposta_erro(
            codigo="requisicao_invalida",
            mensagem="Corpo ou parâmetros fora do contrato.",
            status_code=400,
            detalhes={"erros": err.errors()},
        )

    res, status_code= finalizar_reserva(
        reserva_id=payload.reserva_id, usuario_id=payload.usuario_id
    )
    return jsonify(res), status_code