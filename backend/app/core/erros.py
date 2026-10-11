from flask import jsonify

def resposta_erro(codigo: str, mensagem: str, status_code: int, detalhes: dict = None):
    if detalhes is None:
        detalhes = {}
    return jsonify({
        "erro": {
            "codigo": codigo,
            "mensagem": mensagem,
            "detalhes": detalhes
        }
    }), status_code