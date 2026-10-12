from flask import Flask
from app.core.errors import resposta_erro
from app.routes.livros import livros_bp
from app.routes.reservas import reservas_bp
from app.routes.pedidos import pedidos_bp
from app.routes.webhook import webhook_bp
from app.routes.admin import admin_bp

def create_app():
    app = Flask(__name__)

    app.register_blueprint(livros_bp, url_prefix="/v1/livros")
    app.register_blueprint(reservas_bp, url_prefix="/v1/reservas")
    app.register_blueprint(webhook_bp, url_prefix="/v1/webhooks")
    app.register_blueprint(pedidos_bp, url_prefix="/v1/pedidos")
    app.register_blueprint(admin_bp)

    @app.errorhandler(404)
    def nao_encontrado(e):
        return resposta_erro("nao_encontrado", "Recurso não encontrado.", 404)

    @app.errorhandler(405)
    def metodo_nao_permitido(e):
        return resposta_erro("requisicao_invalida", "Método HTTP não permitido para esta rota.", 400)

    @app.errorhandler(Exception)
    def erro_interno(e):
        return resposta_erro("erro_interno", "Ocorreu um erro interno no servidor.", 500)

    return app

app = create_app()