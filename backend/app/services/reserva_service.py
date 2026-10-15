import os
from datetime import datetime, timedelta, timezone
from app.core.db import get_db
from app.services.helpers import formatar_iso_z, validar_object_id

RESERVA_TTL_SEGUNDOS = int(os.getenv("RESERVA_TTL_SEGUNDOS", 900))

def processar_expiracoes():
    db = get_db()
    agora = datetime.now(timezone.utc)

    reservas_vencidas = list(db.reservas.find({
        "status": "ativa",
        "expira_em": {"$lte": agora}
    }))

    for reserva in reservas_vencidas:
        res_atualizada = db.reservas.find_one_and_update(
            {"_id": reserva["_id"], "status": "ativa"},
            {"$set": {"status": "expirada"}},
            return_document=True
        )

        if res_atualizada:
            for item in res_atualizada.get("itens", []):
                db.livros.update_one(
                    {"sku": item["sku"]},
                    {"$inc": {"disponivel": item["quantidade"]}}
                )

def criar_reserva(cliente_id: str, itens: list):
    processar_expiracoes()
    db = get_db()
    reservados = []

    for item in itens:
        livro = db.livros.find_one_and_update(
            {"sku": item["sku"], "disponivel": {"$gte": item["quantidade"]}},
            {"$inc": {"disponivel": -item["quantidade"]}},
            return_document=True,
        )
        if not livro:
            for r in reservados:
                db.livros.update_one({"sku": r["sku"]}, {"$inc": {"disponivel": r["quantidade"]}})
            return None, _skus_sem_estoque(db, itens) or [item["sku"]]
        reservados.append(
            {"sku": item["sku"], "quantidade": item["quantidade"], "preco_centavos": livro["preco_centavos"]}
        )

    agora = datetime.now(timezone.utc)
    expira_em = agora + timedelta(seconds=RESERVA_TTL_SEGUNDOS)
    res = db.reservas.insert_one(
        {"cliente_id": cliente_id, "itens": reservados, "status": "ativa",
         "criado_em": agora, "expira_em": expira_em}
    )
    return {
        "id": str(res.inserted_id),
        "cliente_id": cliente_id,
        "status": "ativa",
        "itens": reservados,
        "criado_em": formatar_iso_z(agora),
        "expira_em": formatar_iso_z(expira_em),
    }, None


def _skus_sem_estoque(db, itens):
    disponivel = {
        l["sku"]: l["disponivel"]
        for l in db.livros.find({"sku": {"$in": [i["sku"] for i in itens]}})
    }
    return list(dict.fromkeys(
        i["sku"] for i in itens if disponivel.get(i["sku"], 0) < i["quantidade"]
    ))

def obter_reserva_por_id(reserva_id: str):
    processar_expiracoes()
    db = get_db()

    obj_id = validar_object_id(reserva_id)
    if not obj_id:
        return {"erro": {"codigo": "nao_encontrado", "mensagem": "Reserva não encontrada.", "detalhes": {}}}, 404

    reserva = db.reservas.find_one({"_id": obj_id})
    if not reserva:
        return {"erro": {"codigo": "nao_encontrado", "mensagem": "Reserva não encontrada.", "detalhes": {}}}, 404

    reserva["id"] = str(reserva["_id"])
    del reserva["_id"]
    reserva["criado_em"] = formatar_iso_z(reserva.get("criado_em"))
    reserva["expira_em"] = formatar_iso_z(reserva.get("expira_em"))

    return reserva, 200

def listar_todas_reservas():
    processar_expiracoes()
    db = get_db()
    reservas = list(db.reservas.find({}))

    for r in reservas:
        r["id"] = str(r["_id"])
        del r["_id"]
        r["criado_em"] = formatar_iso_z(r.get("criado_em"))
        r["expira_em"] = formatar_iso_z(r.get("expira_em"))

    return {"reservas": reservas}, 200