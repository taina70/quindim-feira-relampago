from datetime import datetime, timedelta, timezone
from bson import ObjectId
from app.core.db import get_db

RESERVA_TTL_SEGUNDOS = 900  # 15 minutos


def criar_reserva(livro_sku: str, quantidade: int, usuario_id: str):
    db = get_db()

    livro_atualizado = db.livros.find_one_and_update(
        {"sku": livro_sku, "disponivel": {"$gte": quantidade}},
        {"$inc": {"disponivel": -quantidade}},
        return_document=False,
    )

    if not livro_atualizado:
        livro_existe = db.livros.find_one({"sku": livro_sku})
        if not livro_existe:
            return {
                "erro": {
                    "codigo": "nao_encontrado",
                    "mensagem": "Livro não encontrado.",
                    "detalhes": {},
                }
            }, 404
        return {
            "erro": {
                "codigo": "estoque_insuficiente",
                "mensagem": "Estoque insuficiente para este livro.",
                "detalhes": {},
            }
        }, 400

    agora = datetime.now(timezone.utc)
    expira_em = agora + timedelta(seconds=RESERVA_TTL_SEGUNDOS)

    reserva_doc = {
        "livro_sku": livro_sku,
        "quantidade": quantidade,
        "usuario_id": usuario_id,
        "status": "ativa",
        "criado_em": agora.isoformat(),
        "expira_em": expira_em.isoformat(),
    }

    resultado = db.reservas.insert_one(reserva_doc)
    reserva_doc["id"] = str(resultado.inserted_id)
    del reserva_doc["_id"]

    return {"reserva": reserva_doc}, 201


def listar_todas_reservas():
    db = get_db()
    reservas = list(db.reservas.find({}))

    for r in reservas:
        r["id"] = str(r["_id"])
        del r["_id"]
        if isinstance(r.get("criado_em"), datetime):
            r["criado_em"] = r["criado_em"].isoformat()
        if isinstance(r.get("expira_em"), datetime):
            r["expira_em"] = r["expira_em"].isoformat()

    return {"reservas": reservas}, 200


def obter_reserva_por_id(reserva_id: str):
    db = get_db()

    try:
        obj_id = ObjectId(reserva_id)
    except Exception:
        return {
            "erro": {
                "codigo": "requisicao_invalida",
                "mensagem": "ID de reserva inválido.",
                "detalhes": {},
            }
        }, 400

    reserva = db.reservas.find_one({"_id": obj_id})

    if not reserva:
        return {
            "erro": {
                "codigo": "nao_encontrado",
                "mensagem": "Reserva não encontrada.",
                "detalhes": {},
            }
        }, 404

    reserva["id"] = str(reserva["_id"])
    del reserva["_id"]
    if isinstance(reserva.get("criado_em"), datetime):
        reserva["criado_em"] = reserva["criado_em"].isoformat()
    if isinstance(reserva.get("expira_em"), datetime):
        reserva["expira_em"] = reserva["expira_em"].isoformat()

    return {"reserva": reserva}, 200


def finalizar_reserva(reserva_id: str, usuario_id: str):
    db = get_db()

    try:
        obj_id = ObjectId(reserva_id)
    except Exception:
        return {
            "erro": {
                "codigo": "requisicao_invalida",
                "mensagem": "ID de reserva inválido.",
                "detalhes": {},
            }
        }, 400

    reserva = db.reservas.find_one({"_id": obj_id, "usuario_id": usuario_id})

    if not reserva:
        return {
            "erro": {
                "codigo": "nao_encontrado",
                "mensagem": "Reserva não encontrada.",
                "detalhes": {},
            }
        }, 404

    if reserva["status"] != "ativa":
        return {
            "erro": {
                "codigo": "requisicao_invalida",
                "mensagem": f"Reserva não pode ser finalizada. Status atual: {reserva['status']}",
                "detalhes": {},
            }
        }, 400

    agora = datetime.now(timezone.utc)
    expira_em_val = reserva["expira_em"]
    expira_em = datetime.fromisoformat(expira_em_val) if isinstance(expira_em_val, str) else expira_em_val
    if expira_em.tzinfo is None:
        expira_em = expira_em.replace(tzinfo=timezone.utc)

    if agora > expira_em:
        db.reservas.update_one({"_id": obj_id}, {"$set": {"status": "expirada"}})
        db.livros.update_one(
            {"sku": reserva["livro_sku"]},
            {"$inc": {"disponivel": reserva["quantidade"]}}
        )
        return {
            "erro": {
                "codigo": "reserva_expirada",
                "mensagem": "Reserva expirou. Crie uma nova reserva.",
                "detalhes": {},
            }
        }, 400

    db.reservas.update_one({"_id": obj_id}, {"$set": {"status": "concluida"}})

    reserva["status"] = "concluida"
    reserva["id"] = str(reserva["_id"])
    del reserva["_id"]

    return {"reserva": reserva}, 200