from datetime import datetime, timezone
from app.core.db import get_db
from app.services.helpers import formatar_iso_z, validar_object_id
from app.services.reserva_service import processar_expiracoes


def _calcular_desconto_e_rateio(itens: list):
    """
    Calcula o desconto progressivo com base na quantidade total
    de itens e realiza o rateio do desconto de forma proporcional aos centavos.
    """
    total_unidades = sum(item["quantidade"] for item in itens)

    if total_unidades in [1, 2]:
        percentual = 0.0
    elif total_unidades in [3, 4]:
        percentual = 0.10
    else:
        percentual = 0.15

    subtotal_centavos = sum(item["preco_centavos"] * item["quantidade"] for item in itens)
    desconto_total_centavos = int(round(subtotal_centavos * percentual))

    linhas = []
    restos = []

    for idx, item in enumerate(itens):
        valor_linha = item["preco_centavos"] * item["quantidade"]

        proporcao = (valor_linha * desconto_total_centavos) / subtotal_centavos if subtotal_centavos > 0 else 0.0
        parte_inteira = int(proporcao)
        resto = proporcao - parte_inteira

        linhas.append({
            "sku": item["sku"],
            "quantidade": item["quantidade"],
            "preco_centavos": item["preco_centavos"],
            "valor_centavos": valor_linha,
            "desconto_centavos": parte_inteira,
            "liquido_centavos": valor_linha - parte_inteira
        })

        restos.append((resto, idx))

    soma_descontos = sum(l["desconto_centavos"] for l in linhas)
    centavos_sobrando = desconto_total_centavos - soma_descontos

    restos.sort(key=lambda x: (-x[0], x[1]))

    for i in range(centavos_sobrando):
        idx_linha = restos[i][1]
        linhas[idx_linha]["desconto_centavos"] += 1
        linhas[idx_linha]["liquido_centavos"] -= 1

    total_centavos = subtotal_centavos - desconto_total_centavos

    return linhas, subtotal_centavos, desconto_total_centavos, total_centavos


def confirmar_reserva(reserva_id: str):
    """
    RN-05 / RN-08: Confirma uma reserva ativa dentro do prazo e gera o pedido
    correspondente com status 'aguardando_pagamento'.
    """
    db = get_db()
    obj_id = validar_object_id(reserva_id)
    if not obj_id:
        return {"erro": {"codigo": "nao_encontrado", "mensagem": "Reserva não encontrada.", "detalhes": {}}}, 404

    processar_expiracoes()

    reserva = db.reservas.find_one({"_id": obj_id})
    if not reserva:
        return {"erro": {"codigo": "nao_encontrado", "mensagem": "Reserva não encontrada.", "detalhes": {}}}, 404

    if reserva.get("status") == "confirmada":
        pedido = db.pedidos.find_one({"reserva_id": str(obj_id)})
        if pedido:
            pedido["id"] = str(pedido["_id"])
            del pedido["_id"]
            pedido["criado_em"] = formatar_iso_z(pedido.get("criado_em"))
            return pedido, 200

    res_confirmada = db.reservas.find_one_and_update(
        {"_id": obj_id, "status": "ativa"},
        {"$set": {"status": "confirmada"}},
        return_document=True
    )

    if not res_confirmada:
        return {"erro": {"codigo": "reserva_expirada", "mensagem": "A reserva expirou.", "detalhes": {}}}, 410

    agora = datetime.now(timezone.utc)
    linhas, subtotal, desconto, total = _calcular_desconto_e_rateio(res_confirmada.get("itens", []))

    doc_pedido = {
        "reserva_id": str(obj_id),
        "cliente_id": res_confirmada["cliente_id"],
        "status": "aguardando_pagamento",
        "linhas": linhas,
        "subtotal_centavos": subtotal,
        "desconto_centavos": desconto,
        "total_centavos": total,
        "criado_em": agora,
        "pago_em": None
    }

    res = db.pedidos.insert_one(doc_pedido)
    doc_pedido["id"] = str(res.inserted_id)
    del doc_pedido["_id"]
    doc_pedido["criado_em"] = formatar_iso_z(doc_pedido["criado_em"])

    return doc_pedido, 201

def obter_pedido_por_id(pedido_id: str):
    db = get_db()
    obj_id = validar_object_id(pedido_id)
    if not obj_id:
        return {"erro": {"codigo": "nao_encontrado", "mensagem": "Pedido não encontrado.", "detalhes": {}}}, 404

    pedido = db.pedidos.find_one({"_id": obj_id})
    if not pedido:
        return {"erro": {"codigo": "nao_encontrado", "mensagem": "Pedido não encontrado.", "detalhes": {}}}, 404

    pedido["id"] = str(pedido["_id"])
    del pedido["_id"]
    pedido["criado_em"] = formatar_iso_z(pedido.get("criado_em"))
    pedido["pago_em"] = formatar_iso_z(pedido.get("pago_em"))

    return pedido, 200