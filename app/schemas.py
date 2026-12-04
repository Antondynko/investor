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
