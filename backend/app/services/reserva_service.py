from datetime import datetime, timedelta, timezone
from app.core.db import get_db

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