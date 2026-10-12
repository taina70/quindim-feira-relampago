from flask import Blueprint, jsonify, request
from pydantic import ValidationError
from app.core.errors import resposta_erro
from app.schemas.reserva import CriarReservaSchema

from app.services.reserva_service import criar_reserva,obter_reserva_por_id,listar_todas_reservas
from app.services.pedido_service import confirmar_reserva, obter_pedido_por_id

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

    itens_dict = [item.model_dump() for item in payload.itens]

    doc_reserva, erro = criar_reserva(
        cliente_id=payload.cliente_id,
        itens=itens_dict
    )

    if erro == "estoque_insuficiente":
        return resposta_erro(
            codigo="estoque_insuficiente",
            mensagem="Estoque insuficiente para um ou mais itens.",
            status_code=400,
            detalhes={}
        )

    return jsonify(doc_reserva), 201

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