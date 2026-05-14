from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class TransactionType(str, Enum):
    deposit = "deposit"
    withdraw = "withdraw"


class Token(BaseModel):
    access_token: str
    token_type: str


class AccountCreate(BaseModel):
    name: str = Field(..., title="Nome da conta", example="Conta corrente principal")


class AccountRead(BaseModel):
    id: int
    name: str
    balance: float

    class Config:
        orm_mode = True


class TransactionCreate(BaseModel):
    type: TransactionType = Field(..., title="Tipo de transação", example="deposit")
    amount: float = Field(..., gt=0, title="Valor da transação", example=150.0)
    description: Optional[str] = Field(None, title="Descrição opcional da transação")


class TransactionRead(BaseModel):
    id: int
    account_id: int
    type: TransactionType
    amount: float
    description: Optional[str]
    timestamp: datetime

    class Config:
        orm_mode = True


class AccountStatement(BaseModel):
    account: AccountRead
    transactions: List[TransactionRead]

    class Config:
        orm_mode = True
