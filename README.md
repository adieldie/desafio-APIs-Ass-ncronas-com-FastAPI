# API Bancária Assíncrona com FastAPI

Neste desafio, desenvolvi uma API RESTful assíncrona usando FastAPI para gerenciar operações bancárias de depósitos, saques e consulta de extratos.

## Principais funcionalidades

- Autenticação JWT para proteger endpoints sensíveis
- Criação de contas bancárias associadas a usuários
- Cadastro de transações de depósito e saque
- Validação de valores negativos e verificação de saldo para saques
- Consulta de extrato com todas as transações de uma conta
- Documentação OpenAPI automática disponível pelo FastAPI

## Tecnologias usadas

- FastAPI
- SQLAlchemy async
- SQLite com `aiosqlite`
- JWT com `python-jose`
- `passlib` para hash de senha

## Estrutura do projeto

- `main.py` — aplicativo FastAPI e endpoints
- `database.py` — configuração da conexão assíncrona com banco SQLite
- `models.py` — modelos de dados de usuário, conta e transação
- `schemas.py` — esquemas Pydantic para entrada e saída de dados
- `auth.py` — autenticação JWT e segurança

## Como executar

1. Instale as dependências:

```bash
pip install -r requirements.txt
```

2. Execute a aplicação:

```bash
uvicorn main:app --reload
```

3. Acesse a documentação interativa:

- Swagger: `http://127.0.0.1:8000/docs`
- Redoc: `http://127.0.0.1:8000/redoc`

## Usuário padrão

Durante a inicialização, o projeto cria um usuário padrão:

- `username`: `admin`
- `password`: `admin123`

Ao fazer login, você recebe um token JWT que deve ser usado no cabeçalho `Authorization: Bearer <token>` para acessar os endpoints protegidos.

## Endpoints principais

- `POST /auth/login` — autenticação e geração de token
- `POST /accounts/` — criação de nova conta bancária
- `GET /accounts/` — listagem de contas do usuário autenticado
- `POST /accounts/{account_id}/transactions` — cadastro de depósito ou saque
- `GET /accounts/{account_id}/statement` — consulta de extrato da conta

## Observações

- Saques só são permitidos se o saldo da conta for suficiente
- Depósitos e saques aceitam apenas valores positivos
- A API foi projetada para ser totalmente assíncrona e eficiente em I/O
# desafio-APIs-Ass-ncronas-com-FastAPI
# desafio-APIs-Ass-ncronas-com-FastAPI
