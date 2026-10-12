import concurrent.futures
from app.core.db import get_db

def test_concorrencia_reserva_estoque_limite(app):
    """
    Testa a concorrência de reservas simultâneas no banco de dados.
    Utiliza o app.test_client() para simular requisições concorrentes.
    """
    client = app.test_client()
    db = get_db()


    db.livros.update_one(
        {"sku": "QND-001"},
        {
            "$set": {
                "titulo": "Livro de Teste Concorrente",
                "autor": "Autor Concorrência",
                "estoque": 10,
                "disponivel": 1,
                "preco_centavos": 2990
            }
        },
        upsert=True
    )

    payload_cliente_1 = {
        "cliente_id": "cli_concorrente_1",
        "itens": [{"sku": "QND-001", "quantidade": 1}]
    }

    payload_cliente_2 = {
        "cliente_id": "cli_concorrente_2",
        "itens": [{"sku": "QND-001", "quantidade": 1}]
    }

    def efetuar_reserva(payload):
        with app.app_context():
            return client.post("/v1/reservas", json=payload)

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        f1 = executor.submit(efetuar_reserva, payload_cliente_1)
        f2 = executor.submit(efetuar_reserva, payload_cliente_2)
        
        res1 = f1.result()
        res2 = f2.result()

    status_codes = [res1.status_code, res2.status_code]

    assert status_codes.count(201) == 1, f"Esperado 1 sucesso (201), mas obteve {status_codes}"

    assert (400 in status_codes or 422 in status_codes), f"A segunda deveria falhar, mas retornou {status_codes}"

    livro_db = db.livros.find_one({"sku": "QND-001"})
    assert livro_db["disponivel"] == 0, f"O estoque disponível deveria ser 0, mas ficou em {livro_db['disponivel']}"
