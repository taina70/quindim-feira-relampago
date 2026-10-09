from datetime import datetime, timedelta, timezone
from app.core.db import get_db
from bson import ObjectId
RESERVA_TTL_SEGUNDOS = 900  # 15 minutos


def criar_reserva(livro_sku: str, quantidade: int, usuario_id: str):
    db = get_db()

    livro_atualizado = db.livros.find_one_and_update(
        {"sku": livro_sku, "estoque": {"$gte": quantidade}},
        {"$inc": {"estoque": -quantidade}},
        return_document=False,
    )

    if not livro_atualizado:
        livro_existe = db.livros.find_one({"sku": livro_sku})
        if not livro_existe:
            return {"erro": "Livro não encontrado", "status_code": 404}
        return {"erro": "Estoque insuficiente para este livro", "status_code": 400}

    agora = datetime.now(timezone.utc)
    expira_em = agora + timedelta(seconds=RESERVA_TTL_SEGUNDOS)

    reserva_doc = {
        "livro_sku": livro_sku,
        "quantidade": quantidade,
        "usuario_id": usuario_id,
        "status": "ativa",
        "criado_em": agora,
        "expira_em": expira_em,
    }

    resultado = db.reservas.insert_one(reserva_doc)
    reserva_doc["id"] = str(resultado.inserted_id)
    del reserva_doc["_id"]

    return {"reserva": reserva_doc, "status_code": 201}

def listar_todas_reservas():
    db = get_db()
    reservas = list(db.reservas.find({}))

    for r in reservas:
        r["id"] = str(r["_id"])
        del r["_id"]

    return {"reservas": reservas, "status_code": 200}

def obter_reserva_por_id(reserva_id: str):
    db = get_db()

    try:
        obj_id = ObjectId(reserva_id)
    except Exception:
        return {"erro": "ID de reserva inválido", "status_code": 400}

    reserva = db.reservas.find_one({"_id": obj_id})

    if not reserva:
        return {"erro": "Reserva não encontrada", "status_code": 404}

    reserva["id"] = str(reserva["_id"])
    del reserva["_id"]

    return {"reserva": reserva, "status_code": 200}


def finalizar_reserva(reserva_id: str, usuario_id: str):
    db = get_db()

    try:
        obj_id = ObjectId(reserva_id)
    except Exception:
        return {"erro": "ID de reserva inválido", "status_code": 400}

    reserva = db.reservas.find_one({"_id": obj_id, "usuario_id": usuario_id})

    if not reserva:
        return {"erro": "Reserva não encontrada", "status_code": 404}

    if reserva["status"] != "ativa":
        return {
            "erro": f"Reserva não pode ser finalizada. Status atual: {reserva['status']}",
            "status_code": 400,
        }

    agora = datetime.now(timezone.utc)
    expira_em = reserva["expira_em"]
    if expira_em.tzinfo is None:
        expira_em = expira_em.replace(tzinfo=timezone.utc)

    if agora > expira_em:

        db.reservas.update_one({"_id": obj_id}, {"$set": {"status": "expirada"}})
        return {"erro": "Reserva expirou. Crie uma nova reserva.", "status_code": 400}

    db.reservas.update_one({"_id": obj_id}, {"$set": {"status": "concluida"}})

    reserva["status"] = "concluida"
    reserva["id"] = str(reserva["_id"])
    del reserva["_id"]

    return {"reserva": reserva, "status_code": 200}
