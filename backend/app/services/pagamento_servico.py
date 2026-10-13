from datetime import datetime, timezone
from app.core.db import get_db
from app.services.helpers import formatar_iso_z, validar_object_id


def processar_webhook_pagamento(dados_evento: dict):
    """
    Atualiza o status do pedido para 'pago' ou 'cancelado' (com devolução de estoque).
    Garante idempotência caso o evento seja reenviado.
    """
    db = get_db()

    pedido_id = dados_evento.get("pedido_id")
    novo_status = dados_evento.get("status") 

    if not pedido_id or not novo_status:
        return {
            "erro": {
                "codigo": "dados_invalidos",
                "mensagem": "É necessário informar pedido_id e status.",
                "detalhes": {}
            }
        }, 400

    obj_id = validar_object_id(pedido_id)
    if not obj_id:
        return {
            "erro": {
                "codigo": "nao_encontrado",
                "mensagem": "Pedido não encontrado.",
                "detalhes": {}
            }
        }, 404

    pedido = db.pedidos.find_one({"_id": obj_id})
    if not pedido:
        return {
            "erro": {
                "codigo": "nao_encontrado",
                "mensagem": "Pedido não encontrado.",
                "detalhes": {}
            }
        }, 404

    status_atual = pedido.get("status")
    if status_atual in ["pago", "cancelado"]:
        pedido["id"] = str(pedido["_id"])
        del pedido["_id"]
        pedido["criado_em"] = formatar_iso_z(pedido.get("criado_em"))
        pedido["pago_em"] = formatar_iso_z(pedido.get("pago_em"))
        return pedido, 200

    agora = datetime.now(timezone.utc)

    if novo_status == "pago":
        pedido_atualizado = db.pedidos.find_one_and_update(
            {"_id": obj_id, "status": "aguardando_pagamento"},
            {"$set": {"status": "pago", "pago_em": agora}},
            return_document=True
        )

    elif novo_status in ["falhou", "cancelado", "recusado", "rejeitado"]:
        pedido_atualizado = db.pedidos.find_one_and_update(
            {"_id": obj_id, "status": "aguardando_pagamento"},
            {"$set": {"status": "cancelado"}},
            return_document=True
        )

        if pedido_atualizado:
            for linha in pedido_atualizado.get("linhas", []):
                db.livros.update_one(
                    {"sku": linha["sku"]},
                    {"$inc": {"disponivel": linha["quantidade"]}}
                )
    else:
        return {
            "erro": {
                "codigo": "status_invalido",
                "mensagem": "Status de pagamento não reconhecido.",
                "detalhes": {}
            }
        }, 422

    if not pedido_atualizado:
        pedido_atualizado = db.pedidos.find_one({"_id": obj_id})

    pedido_atualizado["id"] = str(pedido_atualizado["_id"])
    del pedido_atualizado["_id"]
    pedido_atualizado["criado_em"] = formatar_iso_z(pedido_atualizado.get("criado_em"))
    pedido_atualizado["pago_em"] = formatar_iso_z(pedido_atualizado.get("pago_em"))

    return pedido_atualizado, 200