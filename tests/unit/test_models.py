from datetime import date, datetime

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base
from app.models import Asset, Portfolio, PricePoint, Transaction, TransactionType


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
    session = sessionmaker(bind=engine)(autocommit=False, autoflush=False)
    try:
        yield session
    finally:
        session.close()


def _portfolio(session) -> Portfolio:
    portfolio = Portfolio(name="Портфель", strategy="Консервативная")
    session.add(portfolio)
    session.flush()
    return portfolio


def _asset(session, portfolio: Portfolio, symbol: str = "AAPL") -> Asset:
    asset = Asset(portfolio_id=portfolio.id, symbol=symbol, name="Apple")
    session.add(asset)
    session.flush()
    return asset


def test_cascade_create(db_session):
    portfolio = _portfolio(db_session)
    asset = _asset(db_session, portfolio)
    db_session.add(
        Transaction(
            asset_id=asset.id,
            type=TransactionType.buy,
            quantity=10.0,
            price=150.0,
            date=datetime(2024, 1, 1),
        )
    )
    db_session.add(PricePoint(asset_id=asset.id, date=date(2024, 1, 1), price=155.0))
    db_session.commit()

    assert portfolio.id is not None
    assert portfolio.assets[0].symbol == "AAPL"
    assert len(portfolio.assets[0].transactions) == 1
    assert len(portfolio.assets[0].price_points) == 1


def test_unique_asset_per_portfolio(db_session):
    portfolio = _portfolio(db_session)
    _asset(db_session, portfolio, "AAPL")
    db_session.add(Asset(portfolio_id=portfolio.id, symbol="AAPL", name="Apple"))
    with pytest.raises(IntegrityError):
        db_session.commit()


def test_unique_pricepoint_per_asset_date(db_session):
    portfolio = _portfolio(db_session)
    asset = _asset(db_session, portfolio)
    db_session.add(PricePoint(asset_id=asset.id, date=date(2024, 1, 1), price=155.0))
    db_session.add(PricePoint(asset_id=asset.id, date=date(2024, 1, 1), price=160.0))
    with pytest.raises(IntegrityError):
        db_session.commit()


def test_transaction_requires_asset(db_session):
    db_session.add(
        Transaction(
            asset_id=999,
            type=TransactionType.sell,
            quantity=1.0,
            price=100.0,
            date=datetime(2024, 1, 1),
        )
    )
    with pytest.raises(IntegrityError):
        db_session.commit()
