from flask import Flask, jsonify
from app.core.db import get_db, setup_indexes

app = Flask(__name__)

with app.app_context():
    try:
        setup_indexes()
    except Exception as e:
        print(f"Aviso ao inicializar índices: {e}")

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "mensagem": "API Feira Relâmpago ativa"})

@app.route("/api/livros", methods=["GET"])
def listar_livros():
    db = get_db()
    livros = list(db.livros.find({}, {"_id": 0}))
    return jsonify(livros), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
