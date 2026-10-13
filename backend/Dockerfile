FROM python:3.12-slim

# Instalar uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Copiar arquivos de dependências
COPY pyproject.toml uv.lock README.md ./

# Instalar dependências no ambiente do sistema/virtual sem dev
RUN uv sync --frozen --no-dev

# Copiar o código da aplicação
COPY app ./app

# Expor a porta do Flask/Gunicorn
EXPOSE 8000

# Executar via Gunicorn com 4 workers (atendendo o requisito do desafio)
CMD ["uv", "run", "gunicorn", "--workers", "4", "--bind", "0.0.0.0:8000", "app.main:create_app()"]