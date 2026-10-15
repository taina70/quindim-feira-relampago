from flask import Blueprint, jsonify, request
from pydantic import ValidationError
from app.core.errors import resposta_erro
from app.schemas.reserva import CriarReservaSchema

from app.services.reserva_service import criar_reserva,obter_reserva_por_id,listar_todas_reservas
from app.services.pedido_service import confirmar_reserva, obter_pedido_por_id

reservas_bp = Blueprint("reservas", __name__)

@reservas_bp.route("", methods=["POST"])
def post_reserva():
    try:
        payload = CriarReservaSchema.model_validate(request.get_json(silent=True))
    except ValidationError as err:
        return resposta_erro(
            "requisicao_invalida", "Corpo ou parâmetros fora do contrato.", 400,
            {"erros": err.errors(include_url=False, include_context=False)},
        )

    reserva, skus_faltando = criar_reserva(
        payload.cliente_id, [i.model_dump() for i in payload.itens]
    )
    if skus_faltando:
        return resposta_erro(
            "estoque_insuficiente", "Estoque insuficiente para um ou mais itens.", 409,
            {"skus": skus_faltando},
        )
    return jsonify(reserva), 201

@reservas_bp.route("", methods=["GET"])
def get_todas():
    res, status_code = listar_todas_reservas()
    return jsonify(res), status_code

@reservas_bp.route("/<reserva_id>", methods=["GET"])
def get_reserva(reserva_id):
    res, status_code = obter_reserva_por_id(reserva_id)
    return jsonify(res), status_code

@reservas_bp.route("/<reserva_id>/confirmar", methods=["POST"])
def post_confirmar_reserva(reserva_id):
    res, status_code = confirmar_reserva(reserva_id)
    return jsonify(res), status_code