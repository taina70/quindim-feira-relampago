Dia 1
- Entender se eram dois repositórios ou só um com o front e o back juntos
- Entender se as tecnologias estão com as versões solicitadas
- Decisão: Começar pelo backend
- Entender as dependências
- Erros de versão de Flask
- Entendendo o pyproject.toml
- Configurando a primeira rota e testando no postman e navegador
IA ajudou a relembrar os comandos de verificar versões instaladas()

Dia 2
- Entender onde colocar o dockerfile
-  Decisão: Seeds, DB e schemas dentro de suas pastas para fins de organização e escalabilidade (índices, tabelas, dados fictícios)
- Validar endpoint com o Postman (api/livros)
- Criando serviço de reserva para evitar que clientes não comprem o mesmo livro (operação atômica)
- Entender a necessidade de rotas especificas 
- Decisão: Refatoração de rotas
- Validar endpoint com o Postman (api/reservas)
- Criando a finalização de compras (alteração do status)
- Entender a necessidade das funções de reserva e finalizar reserva estarem no mesmo arquivo
- Decisão: Reserva e finalizar manter no mesmo arquivos e refatorar caso seja necessaŕio mais regras
- Validar endpoint com o Postman (api/reservas/finalizar)
- Erro: 405 ao tentar pegar o métod GET (api/reservas), não existia a rota GET para este fim de ver todas as reservas e apenas uma reserva
- Dados não foram persistidos no banco MongoDB, pois toda vez que sumiu os  dados por causa do comando "docker compose up --build" ao rodar o projeto
- Validar endpoint de ver todas as reservas, apenas uma reservas e finalizar reserva com o Postman
- Criar um README.md especifico para o backend com exemplos e explicações para fins de testes
-  Decisão: Validar as regras de negócio antes de iniciar a criação dos testes 
- Correção parte 1: Substituir "api" por "v1", formato das respostas (helper para erros)
- Problema com cache, foi resolvido limpando ele.
- Correção parte 2: Carrinho, expiração, descontos, webhook
- Entendendo os possiveis problemas em usar "sku" no lugar de "id"
- Decisão: manter o "sku", mas ajustar o código do serviço para evitar possíveis bugs de inconsistência e afins
- Ajustar o dockerfile para manter os dados vindo das seeds
- Validação: Reserva maior que limite disponivel(teste ok)
- Decisão: Novo campo no seed, disponivel
- Criação de teste para validar listagem de livros, adição de reserva, estoque insuficiente 
- Criando fixture 
- Bug: Números flutuantes
- Decisão: Refarar reserva de serviços, confirmação e formação de datas
- Decisão: Refator o schema livros e criar o schema para reserva
- Ajuste no teste e rotas para alinhar com o schema
- Criação de fixture externa
IA ajudou a identificar falhas, como o problemas de cache
Dia 03
- Erro do disponivel expirado não retorna ao disponivel, e ao confirma uma reserva ele some com as reservas.
IA ajudou a entender o melhor cenario para testes únitarios, debugar erro de disponibilidade (problema de conversão de data como string)
Dia 04
- Criação de testar para validar se a expiração funciona, o estoque volta e confirmação funciona com sucesso e com messagem de erro caso seja confirmada depois do tempo de expiração
- Correção para histórico de expiração que não esta sendo salvo
- Ajuste sobre datas e operações atomicas 
- IA ajudou a entrar no banco do mongo via terminal e entender como altera a data de expiração de forma manual, entender o melhor cenario para testes, debugar o motivo de histórico de expiração sumir
- Validar concorrencia, entender melhot sobre unicorn com 4 workers
- Testes para validar concorrencia
- Confirmar se roda com unicorn com 4 workers
Dia 05
- IA ajudou a entender o cenário de teste para concorencia
- Validando o desconto progressivo e o  Rateito do desconto
- Criação de Teste para validar descontro progressivo e rateio de desconto
- IA ajudou a entender  como testar a lógica aplicada nos serviços em relação ao desconto
- Webhook: Criando função e rota de pagamento 
- Decisão: hook de pagamento separado da função de pedido, rota para checar pedido
- Validando no postam a confirmção de pagamento e logo após a alteração
- Criando testes para garantir pagamento 
- Identificação de função nula
- Criando um readme geral
- Implementar o funcionalide de header para o admin
- Criar teste para validar admin com e sem header
- Correção de nome de campo da seed para ficar de acordo com o doc
- IA ajudou a entender problemas de inportação
Dia 06
- Checar assinatura no webhook
- Erro: checkout não autorizado, faltou dados no docker-compose
- Decisão: Esses dados devem vir do env, pois são sensiveis
- Criar testes para validar a assinatura
- IA Ajudou a debugar o erro e criar testes 
- Ajustar README
- Verificar: Avaliação degeral de back, antes de ir pro front
- Ajustar rota para 5000 e não 8000, remover prints, corrigir banco para apagar tudo ao rodar o teste
Dia 07
- Problemas no dockerfile, depencia de desenvolvimento estava sendo impedida
- IA ajudou a debuggar e entender os motivos
- O inicio do frontend 
- IA me ajudou relembrar os comandos 
- Criando rotas com o nuxt
- Decisão: o docker precisa rodar as seeds toda vez que for subir
- Paǵina de livros para selecionar e colocar no modal
- reservas e confirma reserva
- Necessidade de criar componentes, botao e modal
- IA ajudou a refatorar a pagina e criar componentes
- Revisão geral
- Suavizar a reserva no modal
- Necessidade ajusta o banco de teste 
- Necessidade de adicionar mais cenarios
- Analise se funções desnecessarias
- Corrigir testes unitarios
- Ajustar o docker para garatir postas fixas
- Docker testado local
