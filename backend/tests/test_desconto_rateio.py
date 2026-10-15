import pytest
from app.services.pedido_service import _calcular_desconto_e_rateio

def test_desconto_progressivo_faixas():
    """
    RN-07: Valida os percentuais de desconto pelas faixas de quantidade.
    - 1 a 2 itens: 0%
    - 3 a 4 itens: 10%
    - 5 ou mais itens: 15%
    """
    
    itens_2 = [{"sku": "QND-001", "quantidade": 2, "preco_centavos": 1000}]
    _, subtotal, desconto, total = _calcular_desconto_e_rateio(itens_2)
    assert subtotal == 2000
    assert desconto == 0
    assert total == 2000

 
    itens_3 = [{"sku": "QND-001", "quantidade": 3, "preco_centavos": 1000}]
    _, subtotal, desconto, total = _calcular_desconto_e_rateio(itens_3)
    assert subtotal == 3000
    assert desconto == 300
    assert total == 2700

  
    itens_5 = [{"sku": "QND-001", "quantidade": 5, "preco_centavos": 1000}]
    _, subtotal, desconto, total = _calcular_desconto_e_rateio(itens_5)
    assert subtotal == 5000
    assert desconto == 750
    assert total == 4250


def test_rateio_proporcional_sem_perda_de_centavos():
    """
    RN-08: Testa se a soma dos descontos das linhas é RIGOROSAMENTE
    igual ao desconto_centavos total do pedido, cobrindo o caso do Postman.
    """
    itens = [
        {"sku": "QND-001", "quantidade": 2, "preco_centavos": 2990},  
        {"sku": "QND-002", "quantidade": 1, "preco_centavos": 3990}, 
    ]

    linhas, subtotal, desconto, total = _calcular_desconto_e_rateio(itens)

    assert subtotal == 9970
    assert desconto == 997
    assert total == 8973

    soma_descontos_linhas = sum(l["desconto_centavos"] for l in linhas)
    assert soma_descontos_linhas == desconto, (
        f"Divergência de centavos! Desconto total: {desconto}, "
        f"Soma das linhas: {soma_descontos_linhas}"
    )

    for l in linhas:
        assert l["liquido_centavos"] == l["valor_centavos"] - l["desconto_centavos"]


def test_rateio_dizima_com_sobra_de_resto():
    """
    Testa a distribuição do resto de arredondamento em casos de dízima.
    Ex: R$ 10,00 (1000 centavos) de desconto dividido entre itens idênticos.
    """
    itens = [
        {"sku": "QND-001", "quantidade": 1, "preco_centavos": 3333},
        {"sku": "QND-002", "quantidade": 1, "preco_centavos": 3333},
        {"sku": "QND-003", "quantidade": 1, "preco_centavos": 3334},
    ]

    linhas, subtotal, desconto, total = _calcular_desconto_e_rateio(itens)

    assert sum(l["desconto_centavos"] for l in linhas) == desconto


def test_limites_faixas_desconto():
    itens_1 = [{"sku": "QND-001", "quantidade": 1, "preco_centavos": 1000}]
    _, subtotal, desconto, total = _calcular_desconto_e_rateio(itens_1)

    assert subtotal == 1000
    assert desconto == 0
    assert total == 1000

    itens_4 = [{"sku": "QND-001", "quantidade": 4, "preco_centavos": 1000}]
    _, subtotal, desconto, total = _calcular_desconto_e_rateio(itens_4)

    assert subtotal == 4000
    assert desconto == 400
    assert total == 3600


def test_consistencia_financeira():
    itens = [
        {"sku": "QND-001", "quantidade": 2, "preco_centavos": 1999},
        {"sku": "QND-002", "quantidade": 3, "preco_centavos": 2999},
    ]

    linhas, subtotal, desconto, total = _calcular_desconto_e_rateio(itens)

    assert subtotal == sum(linha["valor_centavos"] for linha in linhas)
    assert desconto == sum(linha["desconto_centavos"] for linha in linhas)
    assert total == subtotal - desconto
    assert total == sum(linha["liquido_centavos"] for linha in linhas)
