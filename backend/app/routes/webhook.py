from flask import Blueprint, request, jsonify
from app.services.pagamento_servico import processar_webhook_pagamento

webhook_bp = Blueprint("webhook", __name__)

@webhook_bp.route("/pagamento", methods=["POST"])
def receber_webhook_pagamento():
    dados = request.get_json() or {}
    resposta, status_code = processar_webhook_pagamento(dados)
    return jsonify(resposta), status_code