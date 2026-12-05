from datetime import datetime

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app import main
from app.models import TransactionType
from app.schemas import BrokerData, BrokerPosition, BrokerTransaction


@pytest.fixture
def client(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    session_factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    monkeypatch.setattr(main, "engine", engine)
    monkeypatch.setattr(main, "SessionLocal", session_factory)

    with TestClient(main.app) as test_client:
        yield test_client


@pytest.fixture
def mock_broker_data() -> BrokerData:
    return BrokerData(
        positions=[
            BrokerPosition(symbol="AAPL", name="Apple", quantity=10.0, last_price=150.0),
            BrokerPosition(symbol="MSFT", name="Microsoft", quantity=5.0, last_price=300.0),
        ],
        transactions=[
            BrokerTransaction(
                symbol="AAPL",
                type=TransactionType.buy,
                quantity=10.0,
                price=140.0,
                date=datetime(2024, 1, 1),
            )
        ],
    )


@pytest.fixture
def mock_broker(monkeypatch, mock_broker_data):
    monkeypatch.setattr(main, "fetch_broker_data", lambda: mock_broker_data)
    return mock_broker_data


@pytest.fixture
def mock_llm(monkeypatch):
    def fake_ask(question, portfolio_data, strategy):
        return {
            "answer": "Держите позицию",
            "model": "gpt-4o-mini",
            "prompt_tokens": 12,
            "completion_tokens": 7,
            "duration_ms": 42,
        }

    monkeypatch.setattr(main, "ask_portfolio", fake_ask)
    return fake_ask
