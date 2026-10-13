import concurrent.futures
import requests
import pytest

BASE_URL = "http://localhost:8000/v1"

@pytest.mark.e2e
def test_concorrencia_real_gunicorn_4_workers():
    """
    Teste End-to-End: dispara 15 reservas simultâneas via HTTP real
    contra os 4 workers do Gunicorn rodando no Docker.
    """
    try:
        res = requests.post(
            f"{BASE_URL}/admin/reset",
            headers={"X-Admin-Token": "token-admin-seguro"},
            timeout=2
        )
    except requests.exceptions.ConnectionError:
        pytest.skip("Servidor Docker não está rodando na porta 8000. Pulando teste E2E.")

    def fazer_reserva(cliente_idx):
        payload = {
            "cliente_id": f"cli_concorrente_{cliente_idx}",
            "itens": [{"sku": "QND-001", "quantidade": 1}]
        }
        return requests.post(f"{BASE_URL}/reservas", json=payload)

    with concurrent.futures.ThreadPoolExecutor(max_workers=15) as executor:
        futures = [executor.submit(fazer_reserva, i) for i in range(15)]
        respostas = [f.result() for f in concurrent.futures.as_completed(futures)]

    sucessos = [r for r in respostas if r.status_code == 201]
    falhas_estoque = [r for r in respostas if r.status_code == 409]

    assert len(sucessos) == 10
    assert len(falhas_estoque) == 5

    res_livros = requests.get(f"{BASE_URL}/livros").json()
    livro_qnd001 = next(l for l in res_livros["livros"] if l["sku"] == "QND-001")
    assert livro_qnd001["disponivel"] == 0
    