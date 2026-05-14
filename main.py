from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth import get_current_user
from database import AsyncSessionLocal, engine, get_session
from models import Account, Transaction, TransactionType, User, Base
from schemas import (
    AccountCreate,
    AccountRead,
    AccountStatement,
    TransactionCreate,
    TransactionRead,
    Token,
)
from auth import authenticate_user, create_access_token, get_password_hash

app = FastAPI(
    title="API Bancária Assíncrona",
    description="API RESTful para gerenciar depósitos, saques e extratos de contas bancárias com autenticação JWT.",
    version="1.0.0",
)


@app.on_event("startup")
async def startup_event():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.username == "admin"))
        admin = result.scalars().first()
        if admin is None:
            admin = User(username="admin", hashed_password=get_password_hash("admin123"))
            account = Account(name="Conta Padrão", balance=0.0, owner=admin)
            session.add_all([admin, account])
            await session.commit()


@app.post("/auth/login", response_model=Token, summary="Login de usuário")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    async with AsyncSessionLocal() as session:
        user = await authenticate_user(session, form_data.username, form_data.password)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Usuário ou senha inválidos",
                headers={"WWW-Authenticate": "Bearer"},
            )

    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}


@app.post(
    "/accounts/",
    response_model=AccountRead,
    summary="Criar uma nova conta bancária",
)
async def create_account(
    account_create: AccountCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    account = Account(name=account_create.name, balance=0.0, owner_id=current_user.id)
    session.add(account)
    await session.commit()
    await session.refresh(account)
    return AccountRead(id=account.id, name=account.name, balance=account.balance)


@app.get(
    "/accounts/",
    response_model=list[AccountRead],
    summary="Listar contas do usuário autenticado",
)
async def list_accounts(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(select(Account).where(Account.owner_id == current_user.id))
    accounts = result.scalars().all()
    return [AccountRead(id=account.id, name=account.name, balance=account.balance) for account in accounts]


@app.post(
    "/accounts/{account_id}/transactions",
    response_model=TransactionRead,
    summary="Registrar depósito ou saque em uma conta",
)
async def create_transaction(
    account_id: int,
    transaction_data: TransactionCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    if transaction_data.amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="O valor da transação deve ser maior que zero.",
        )

    result = await session.execute(
        select(Account).where(Account.id == account_id, Account.owner_id == current_user.id)
    )
    account = result.scalars().first()
    if account is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conta não encontrada.")

    if transaction_data.type == TransactionType.withdraw and account.balance < transaction_data.amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Saldo insuficiente para realizar o saque.",
        )

    transaction = Transaction(
        account_id=account.id,
        type=transaction_data.type,
        amount=transaction_data.amount,
        description=transaction_data.description,
    )
    account.balance += transaction_data.amount if transaction_data.type == TransactionType.deposit else -transaction_data.amount

    session.add(transaction)
    session.add(account)
    await session.commit()
    await session.refresh(transaction)

    return TransactionRead(
        id=transaction.id,
        type=transaction.type,
        amount=transaction.amount,
        description=transaction.description,
        timestamp=transaction.timestamp,
        account_id=transaction.account_id,
    )


@app.get(
    "/accounts/{account_id}/statement",
    response_model=AccountStatement,
    summary="Exibir extrato completo da conta",
)
async def get_statement(
    account_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Account).where(Account.id == account_id, Account.owner_id == current_user.id)
    )
    account = result.scalars().first()
    if account is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conta não encontrada.")

    result = await session.execute(
        select(Transaction).where(Transaction.account_id == account.id).order_by(Transaction.timestamp.desc())
    )
    transactions = result.scalars().all()

    return AccountStatement(
        account=AccountRead(id=account.id, name=account.name, balance=account.balance),
        transactions=[
            TransactionRead(
                id=t.id,
                type=t.type,
                amount=t.amount,
                description=t.description,
                timestamp=t.timestamp,
                account_id=t.account_id,
            )
            for t in transactions
        ],
    )
