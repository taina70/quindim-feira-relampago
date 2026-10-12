from flask import Blueprint, jsonify
from app.services.pedido_service import obter_pedido_por_id

pedidos_bp = Blueprint("pedidos", __name__)

@pedidos_bp.route("/<pedido_id>", methods=["GET"])
def buscar_pedido(pedido_id):
    resposta, status_code = obter_pedido_por_id(pedido_id)
    return jsonify(resposta), status_code