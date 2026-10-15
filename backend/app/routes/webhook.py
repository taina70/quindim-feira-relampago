import hashlib
import hmac
import os
from datetime import datetime
from typing import Literal

from flask import Blueprint, jsonify, request
from pydantic import BaseModel, ValidationError

from app.core.errors import resposta_erro
from app.services.pagamento_servico import processar_evento

webhook_bp = Blueprint("webhook", __name__)


class EventoPagamento(BaseModel):
    evento_id: str
    pedido_id: str
    tipo: Literal["pago", "recusado"]
    ocorrido_em: datetime


def assinatura_valida(corpo: bytes, assinatura: str) -> bool:
    segredo = os.getenv("WEBHOOK_SEGREDO", "").encode()
    esperada = hmac.new(segredo, corpo, hashlib.sha256).hexdigest()
    return hmac.compare_digest(esperada, assinatura or "")


@webhook_bp.route("/pagamento", methods=["POST"])
def receber_webhook_pagamento():
    corpo = request.get_data()
    if not assinatura_valida(corpo, request.headers.get("X-Assinatura")):
        return resposta_erro("nao_autorizado", "Assinatura inválida ou ausente.", 401)

    try:
        evento = EventoPagamento.model_validate_json(corpo)
    except ValidationError as err:
        return resposta_erro(
            "requisicao_invalida", "Corpo fora do contrato.", 400,
            {"erros": err.errors(include_url=False, include_context=False)},
        )

    processar_evento(evento)
    return jsonify({"recebido": True}), 200