# Backend - Feira Relâmpago
# 📚 Feira Relâmpago API (Backend)

API Backend desenvolvida em Python com Flask e MongoDB para gerenciamento de vendas de livros em tempo real ("Flash Sale"). O sistema previne sobrepovoamento de estoque (*overbooking*) através de chamadas atômicas no banco de dados e controle de reservas temporárias (TTL de 15 minutos).

---

## 🛠️ Tecnologias Utilizadas

- **Linguagem:** Python 3.12+
- **Framework:** Flask (Blueprints, Service Layer)
- **Banco de Dados:** MongoDB (com `pymongo` e volume persistente)
- **Validação de Dados:** Pydantic
- **Servidor de Produção:** Gunicorn
- **Containerização:** Docker & Docker Compose

---

## 🚀 Como Rodar o Projeto

### Pré-requisitos
- Docker e Docker Compose instalados.

### Passos
1. Certifique-se de estar na raiz do projeto onde está o arquivo `docker-compose.yml`.
2. Suba a aplicação e o banco de dados:
   ```bash
   docker compose up --build -d


📌 Endpoints da API
1. Catálogo de Livros
- Lista todos os livros disponíveis e seus estoques - GET (/api/livros)


2. Reservas
- Criar Reserva (POST /v1/reservas)
- Lista todas as reservas cadastradas
- Cria uma nova reserva de 15 min e decrementa o estoque - POST (/v1/reservas)
- Busca os detalhes de uma reserva específica por ID - GET (/reservas/id)
- Finaliza a compra (checkout) de uma reserva ativa - POST (/v1/reservas/finalizar)

3. Pedidos
- Consulta o estado atual de um pedido - GET /v1/pedidos/<id>

4. Webhooks de Pagamento
- Processa notificações assíncronas do gateway de pagamento - POST /v1/webhooks/pagamento

5. Admin
- Reseta banco para o seed inicial - POST (/v1/admin/reset)

6. Healthz 
Healthcheck de conexão com o MongoDB - GET (/healthz)


🧪 Exemplos de Requisições

1. Criar Reserva

{
  "cliente_id": "cli_123",
  "itens": [
    {
      "sku": "QND-001",
      "quantidade": 3
    }
  ]
}

2. Confirmar Reserva e Gerar Pedido
{
  "pedido_id": "670183300000000000000000",
  "status": "pago"
}

🧪 Executando os Testes Automatizado e seeds

docker compose exec backend uv run pytest -v

docker compose exec backend uv run python -m app.scripts.seed

🖥️ Páginas do Frontend (http://localhost:3000)


1 - Catálogo de Livros - Exibe a lista de livros (/)
2 - Gestão de Reserva - Painel para acompanhamento das reservas efetuadas (/reservas)
3 -
