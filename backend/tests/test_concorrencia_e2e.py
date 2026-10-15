import concurrent.futures
import json
import urllib.request
import urllib.error
import pytest
import os

BASE_URL = "http://localhost:8000/v1"
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "segredo-admin-exemplo")

class ResponseWrapper:
    """Simula a interface de resposta do requests/httpx usando urllib nativo"""
    def __init__(self, status_code, body):
        self.status_code = status_code
        self._body = body

    def json(self):
        return json.loads(self._body.decode("utf-8"))

def _make_request(url, method="GET", data=None, headers=None):
    if headers is None:
        headers = {}
    
    payload = None
    if data is not None:
        payload = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=payload, headers=headers, method=method)
    
    try:
        with urllib.request.urlopen(req, timeout=2.0) as resp:
            return ResponseWrapper(resp.status, resp.read())
    except urllib.error.HTTPError as e:
        return ResponseWrapper(e.code, e.read())

@pytest.mark.e2e
def test_concorrencia_real_gunicorn_4_workers():
    """
    Teste End-to-End: dispara 15 reservas simultâneas via HTTP real
    contra os 4 workers do Gunicorn rodando no Docker.
    """
    try:
        res = _make_request(
            f"{BASE_URL}/admin/reset",
            method="POST",
            headers={"X-Admin-Token": ADMIN_TOKEN}
        )
    except urllib.error.URLError:
        pytest.skip("Servidor Docker não está rodando na porta 8000. Pulando teste E2E.")
    
    assert res.status_code == 204, (
        f"Falha ao resetar estoque: HTTP {res.status_code} — {res._body!r}"
    )

    def fazer_reserva(cliente_idx):
        payload = {
            "cliente_id": f"cli_concorrente_{cliente_idx}",
            "itens": [{"sku": "QND-001", "quantidade": 1}]
        }
        return _make_request(f"{BASE_URL}/reservas", method="POST", data=payload)

    with concurrent.futures.ThreadPoolExecutor(max_workers=15) as executor:
        futures = [executor.submit(fazer_reserva, i) for i in range(15)]
        respostas = [f.result() for f in concurrent.futures.as_completed(futures)]

    sucessos = [r for r in respostas if r.status_code == 201]
    falhas_estoque = [r for r in respostas if r.status_code in (409, 400)]

    assert len(sucessos) == 10
    assert len(falhas_estoque) == 5

    res_livros = _make_request(f"{BASE_URL}/livros").json()
    livro_qnd001 = next(l for l in res_livros["livros"] if l["sku"] == "QND-001")
    assert livro_qnd001["disponivel"] == 0