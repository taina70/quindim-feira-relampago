from pymongo.errors import DuplicateKeyError

from app.core.db import get_db
from app.services.helpers import validar_object_id


def processar_evento(evento) -> None:
    db = get_db()

    try:
        db.eventos.insert_one({"_id": evento.evento_id})
    except DuplicateKeyError:
        return

    obj_id = validar_object_id(evento.pedido_id)
    if not obj_id:
        return

    aguardando = {"_id": obj_id, "status": "aguardando_pagamento"}

    if evento.tipo == "pago":
        db.pedidos.update_one(
            aguardando,
            {"$set": {"status": "pago", "pago_em": evento.ocorrido_em}},
        )
        return

    pedido = db.pedidos.find_one_and_update(aguardando, {"$set": {"status": "cancelado"}})
    if pedido: 
        for linha in pedido["linhas"]:
            db.livros.update_one(
                {"sku": linha["sku"]}, {"$inc": {"disponivel": linha["quantidade"]}}
            )