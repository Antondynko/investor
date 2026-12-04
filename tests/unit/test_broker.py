from datetime import datetime

import pytest
from sqlalchemy import create_engine, event, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.broker import sync_to_db
from app.db import Base
from app.models import Asset, Portfolio, PricePoint, Transaction
from app.schemas import BrokerData, BrokerPosition, BrokerTransaction, TransactionType


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def _enable_fk(dbapi_connection, _):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)(autoflush=False, expire_on_commit=False)
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def broker_data() -> BrokerData:
    return BrokerData(
        positions=[
            BrokerPosition(symbol="AAPL", name="Apple", quantity=10.0, last_price=150.0),
            BrokerPosition(symbol="AAPL", name="Apple", quantity=10.0, last_price=151.0),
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


def _portfolio(session) -> Portfolio:
    portfolio = Portfolio(name="Основной", strategy="")
    session.add(portfolio)
    session.commit()
    session.refresh(portfolio)
    return portfolio


def test_fetch_parse(broker_data):
    # Схемы парсят корректно; идемпотентность позиций на уровне модели.
    assert len(broker_data.positions) == 2
    assert broker_data.positions[0].symbol == "AAPL"
    assert broker_data.transactions[0].type == TransactionType.buy


def test_sync_creates_assets_transactions_pricepoints(db_session, broker_data):
    portfolio = _portfolio(db_session)
    positions, transactions = sync_to_db(db_session, broker_data, portfolio.id)

    assert positions == 2
    assert transactions == 1

    assets = db_session.scalars(select(Asset)).all()
    assert len(assets) == 1
    assert assets[0].symbol == "AAPL"

    price_points = db_session.scalars(select(PricePoint)).all()
    assert len(price_points) == 1

    db_transactions = db_session.scalars(select(Transaction)).all()
    assert len(db_transactions) == 1


def test_sync_is_idempotent(db_session, broker_data):
    portfolio = _portfolio(db_session)
    sync_to_db(db_session, broker_data, portfolio.id)
    positions, transactions = sync_to_db(db_session, broker_data, portfolio.id)

    assert positions == 2
    assert transactions == 1

    assert len(db_session.scalars(select(Asset)).all()) == 1
    assert len(db_session.scalars(select(PricePoint)).all()) == 1
    assert len(db_session.scalars(select(Transaction)).all()) == 1
