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
- Criar Reserva (POST /api/reservas)
- Lista todas as reservas cadastradas
- Cria uma nova reserva de 15 min e decrementa o estoque - POST (/api/reservas)
- Busca os detalhes de uma reserva específica por ID - GET (/api/reservas/id)
- Finaliza a compra (checkout) de uma reserva ativa - POST (/api/reservas/finalizar)


🧪 Exemplos de Requisições

{
  "livro_sku": "LIV001",
  "quantidade": 1,
  "usuario_id": "user123"
}

Finalizar Reserva (POST /api/reservas/finalizar)

{
  "reserva_id": "65f123456789...",
  "usuario_id": "user123"
}