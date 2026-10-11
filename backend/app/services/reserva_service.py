import os
from datetime import datetime, timedelta, timezone
from app.core.db import get_db
from app.services.helpers import formatar_iso_z, validar_object_id

RESERVA_TTL_SEGUNDOS = int(os.getenv("RESERVA_TTL_SEGUNDOS", 900))

def _converter_para_datetime(valor):
    if not valor:
        return None
    if isinstance(valor, datetime):
        return valor.replace(tzinfo=timezone.utc) if valor.tzinfo is None else valor
    if isinstance(valor, str):
        try:
            dt = datetime.fromisoformat(valor.replace("Z", "+00:00"))
            return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt
        except ValueError:
            return None
    return None

def processar_expiracoes():
    db = get_db()
    agora = datetime.now(timezone.utc)

    reservas_vencidas = list(db.reservas.find({
        "status": "ativa",
        "expira_em": {"$lt": agora}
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
    itens_reservados = []

    for item in itens:
        sku = item["sku"]
        qtd = item["quantidade"]

        livro = db.livros.find_one_and_update(
            {"sku": sku, "disponivel": {"$gte": qtd}},
            {"$inc": {"disponivel": -qtd}},
            return_document=True
        )

        if not livro:
            for ja_reservado in itens_reservados:
                db.livros.update_one(
                    {"sku": ja_reservado["sku"]},
                    {"$inc": {"disponivel": ja_reservado["quantidade"]}}
                )
            return None, "estoque_insuficiente"

        itens_reservados.append({
            "sku": sku,
            "quantidade": qtd,
            "preco_centavos": livro["preco_centavos"]
        })

    agora = datetime.now(timezone.utc)
    expira_em = agora + timedelta(seconds=RESERVA_TTL_SEGUNDOS)

    doc_banco = {
        "cliente_id": cliente_id,
        "itens": itens_reservados,
        "status": "ativa",
        "criado_em": agora,
        "expira_em": expira_em
    }

    res = db.reservas.insert_one(doc_banco)

    resposta_api = {
        "id": str(res.inserted_id),
        "cliente_id": cliente_id,
        "itens": itens_reservados,
        "status": "ativa",
        "criado_em": formatar_iso_z(agora),
        "expira_em": formatar_iso_z(expira_em)
    }

    return resposta_api, None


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