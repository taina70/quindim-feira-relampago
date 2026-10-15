from flask import Flask
from werkzeug.exceptions import HTTPException

from app.core.db import setup_indexes
from app.core.errors import resposta_erro
from app.routes.admin import admin_bp
from app.routes.livros import livros_bp
from app.routes.pedidos import pedidos_bp
from app.routes.reservas import reservas_bp
from app.routes.webhook import webhook_bp
from app.scripts.seed import garantir_seed


def create_app():
    app = Flask(__name__)

    app.register_blueprint(livros_bp, url_prefix="/v1/livros")
    app.register_blueprint(reservas_bp, url_prefix="/v1/reservas")
    app.register_blueprint(webhook_bp, url_prefix="/v1/webhooks")
    app.register_blueprint(pedidos_bp, url_prefix="/v1/pedidos")
    app.register_blueprint(admin_bp)

    @app.errorhandler(HTTPException)
    def erro_http(e):
        if e.code == 404:
            return resposta_erro("nao_encontrado", "Recurso não encontrado.", 404)
        return resposta_erro("requisicao_invalida", e.description or "Requisição inválida.", 400)

    @app.errorhandler(Exception)
    def erro_interno(e):
        app.logger.exception(e)
        return resposta_erro("erro_interno", "Erro interno no servidor.", 500)

    setup_indexes()
    garantir_seed()
    return app


app = create_app()