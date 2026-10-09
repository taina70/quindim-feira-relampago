from flask import Flask, jsonify
from app.core.db import setup_indexes
from app.routes.livros import livros_bp
from app.routes.reservas import reservas_bp

app = Flask(__name__)

app.register_blueprint(livros_bp)
app.register_blueprint(reservas_bp)

with app.app_context():
    try:
        setup_indexes()
    except Exception as e:
        print(f"Aviso ao inicializar índices: {e}")


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "mensagem": "API Feira Relâmpago ativa"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)