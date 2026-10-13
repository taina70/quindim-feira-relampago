import hashlib
import hmac
import os
from flask import Blueprint, jsonify, request
from app.services.pagamento_servico import processar_webhook_pagamento

webhook_bp = Blueprint("webhook", __name__)

def validar_assinatura_webhook(payload_bytes: bytes, assinatura_cabecalho: str) -> bool:
    segredo = os.getenv("WEBHOOK_SEGREDO", "segredo-de-exemplo").encode("utf-8")
    hmac_calculado = hmac.new(segredo, payload_bytes, hashlib.sha256).hexdigest()

    print("\n--- DEBUG WEBHOOK ---")
    print(f"Segredo usado no Flask: {os.getenv('WEBHOOK_SEGREDO')}")
    print(f"Payload bruto recebido (bytes): {payload_bytes}")
    print(f"Assinatura do Header (Postman): {assinatura_cabecalho}")
    print(f"Assinatura Calculada (Flask):   {hmac_calculado}")
    print("---------------------\n")

    if not assinatura_cabecalho:
        return False

    return hmac.compare_digest(hmac_calculado, assinatura_cabecalho)

@webhook_bp.route("/pagamento", methods=["POST"])
def receber_webhook_pagamento():
    raw_body = request.get_data()
    assinatura = request.headers.get("X-Signature") or request.headers.get("x-signature")

    if not validar_assinatura_webhook(raw_body, assinatura):
        return jsonify({
            "erro": {
                "codigo": "nao_autorizado",
                "mensagem": "Assinatura do webhook inválida ou ausente.",
                "detalhes": {}
            }
        }), 401

    dados = request.get_json() or {}
    resposta, status_code = processar_webhook_pagamento(dados)
    return jsonify(resposta), status_code
