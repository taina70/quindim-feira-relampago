from concurrent.futures import ThreadPoolExecutor

from app.core.db import get_db

TOTAL_REQUISICOES = 20


def test_concorrencia_reserva_estoque_limite(app):
    """RN-04: 20 reservas simultâneas para 10 unidades. Só 10 passam e nada fica negativo."""
    db = get_db()
    assert db.livros.find_one({"sku": "QND-001"})["disponivel"] == 10

    def efetuar_reserva(i):
        client = app.test_client() 
        return client.post(
            "/v1/reservas",
            json={
                "cliente_id": f"cli_concorrente_{i}",
                "itens": [{"sku": "QND-001", "quantidade": 1}],
            },
        )

    with ThreadPoolExecutor(max_workers=TOTAL_REQUISICOES) as executor:
        respostas = list(executor.map(efetuar_reserva, range(TOTAL_REQUISICOES)))

    codigos = [r.status_code for r in respostas]
    assert codigos.count(201) == 10, codigos
    assert codigos.count(409) == 10, codigos

    livro = db.livros.find_one({"sku": "QND-001"})
    assert livro["disponivel"] == 0
    assert db.reservas.count_documents({"status": "ativa"}) == 10