from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError

from app.core.db import get_db
from app.services.helpers import formatar_iso_z, validar_object_id
from app.services.reserva_service import processar_expiracoes


def _erro(codigo, mensagem, status):
    return {"erro": {"codigo": codigo, "mensagem": mensagem, "detalhes": {}}}, status


def _calcular_desconto_e_rateio(itens: list):
    """Desconto progressivo (RN-07) e rateio por maior resto (RN-08), só com inteiros."""
    unidades = sum(i["quantidade"] for i in itens)
    percentual = 0 if unidades <= 2 else 10 if unidades <= 4 else 15

    valores = [i["preco_centavos"] * i["quantidade"] for i in itens]
    subtotal = sum(valores)
    desconto_total = (subtotal * percentual + 50) // 100 

    if subtotal:
        partes = [v * desconto_total // subtotal for v in valores]
        restos = [v * desconto_total % subtotal for v in valores]
    else:
        partes = [0] * len(valores)
        restos = [0] * len(valores)

    sobra = desconto_total - sum(partes)
    ordem = sorted(range(len(itens)), key=lambda i: (-restos[i], i))
    for idx in ordem[:sobra]:
        partes[idx] += 1

    linhas = [
        {
            "sku": item["sku"],
            "quantidade": item["quantidade"],
            "preco_centavos": item["preco_centavos"],
            "valor_centavos": valores[i],
            "desconto_centavos": partes[i],
            "liquido_centavos": valores[i] - partes[i],
        }
        for i, item in enumerate(itens)
    ]
    return linhas, subtotal, desconto_total, subtotal - desconto_total


def serializar_pedido(pedido: dict) -> dict:
    pedido = dict(pedido)
    pedido["id"] = str(pedido.pop("_id"))
    pedido["criado_em"] = formatar_iso_z(pedido.get("criado_em"))
    pedido["pago_em"] = formatar_iso_z(pedido.get("pago_em"))
    return pedido


def confirmar_reserva(reserva_id: str):
    db = get_db()
    obj_id = validar_object_id(reserva_id)
    if not obj_id:
        return _erro("nao_encontrado", "Reserva não encontrada.", 404)

    processar_expiracoes()

    reserva = db.reservas.find_one({"_id": obj_id})
    if not reserva:
        return _erro("nao_encontrado", "Reserva não encontrada.", 404)

    existente = db.pedidos.find_one({"reserva_id": str(obj_id)})
    if existente:
        return serializar_pedido(existente), 200

    if reserva["status"] != "ativa":
        return _erro("reserva_expirada", "A reserva expirou.", 410)

    linhas, subtotal, desconto, total = _calcular_desconto_e_rateio(reserva["itens"])
    doc = {
        "reserva_id": str(obj_id),
        "cliente_id": reserva["cliente_id"],
        "status": "aguardando_pagamento",
        "linhas": linhas,
        "subtotal_centavos": subtotal,
        "desconto_centavos": desconto,
        "total_centavos": total,
        "criado_em": datetime.now(timezone.utc),
        "pago_em": None,
    }

    try:
        doc["_id"] = db.pedidos.insert_one(doc).inserted_id
    except DuplicateKeyError:
        existente = db.pedidos.find_one({"reserva_id": str(obj_id)})
        return serializar_pedido(existente), 200

    confirmada = db.reservas.find_one_and_update(
        {"_id": obj_id, "status": "ativa", "expira_em": {"$gt": datetime.now(timezone.utc)}},
        {"$set": {"status": "confirmada"}},
    )
    if not confirmada: 
        db.pedidos.delete_one({"_id": doc["_id"]})
        return _erro("reserva_expirada", "A reserva expirou.", 410)

    return serializar_pedido(doc), 201


def obter_pedido_por_id(pedido_id: str):
    obj_id = validar_object_id(pedido_id)
    pedido = get_db().pedidos.find_one({"_id": obj_id}) if obj_id else None
    if not pedido:
        return _erro("nao_encontrado", "Pedido não encontrado.", 404)
    return serializar_pedido(pedido), 200
