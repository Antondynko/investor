from datetime import datetime

from pydantic import BaseModel

from app.models import TransactionType


class BrokerPosition(BaseModel):
    symbol: str
    name: str
    quantity: float
    last_price: float


class BrokerTransaction(BaseModel):
    symbol: str
    type: TransactionType
    quantity: float
    price: float
    date: datetime


class BrokerData(BaseModel):
    positions: list[BrokerPosition]
    transactions: list[BrokerTransaction]


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str | None
    model: str
    prompt_tokens: int
    completion_tokens: int
    duration_ms: int


class PortfolioUpdate(BaseModel):
    name: str | None = None
    strategy: str | None = None
