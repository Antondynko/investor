from datetime import date, datetime

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Asset, Portfolio, PricePoint, Transaction
from app.schemas import BrokerData


class BrokerError(Exception):
    """Ошибка обращения к API брокера."""


def fetch_broker_data() -> BrokerData:
    try:
        response = httpx.get(
            settings.BROKER_API_URL,
            headers={"Authorization": f"Bearer {settings.BROKER_API_TOKEN}"},
            timeout=10.0,
        )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise BrokerError(f"Не удалось получить данные от брокера: {exc}") from exc
    return BrokerData.model_validate(response.json())


def _get_or_create_asset(session: Session, portfolio_id: int, symbol: str, name: str) -> Asset:
    asset = session.scalar(
        select(Asset).where(Asset.portfolio_id == portfolio_id, Asset.symbol == symbol)
    )
    if asset is None:
        asset = Asset(portfolio_id=portfolio_id, symbol=symbol, name=name)
        session.add(asset)
        session.flush()
    return asset


def _upsert_price_point(session: Session, asset_id: int, date: date, price: float) -> None:
    price_point = session.scalar(
        select(PricePoint).where(PricePoint.asset_id == asset_id, PricePoint.date == date)
    )
    if price_point is None:
        session.add(PricePoint(asset_id=asset_id, date=date, price=price))
        session.flush()
    else:
        price_point.price = price


def sync_to_db(session: Session, data: BrokerData, portfolio_id: int) -> tuple[int, int]:
    """Write broker data to DB; returns (synced positions, transactions)."""
    names = {p.symbol: p.name for p in data.positions}

    # Идемпотентность по позициям: пересчитываем на месте, без дублей.
    for position in data.positions:
        asset = _get_or_create_asset(session, portfolio_id, position.symbol, position.name)
        _upsert_price_point(session, asset.id, date.today(), position.last_price)

    existing = {
        (t.asset_id, t.type.value, t.quantity, t.price, t.date.replace(tzinfo=None))
        for t in session.scalars(
            select(Transaction).join(Asset).where(Asset.portfolio_id == portfolio_id)
        )
    }

    for transaction in data.transactions:
        asset = _get_or_create_asset(
            session, portfolio_id, transaction.symbol, names.get(transaction.symbol, transaction.symbol)
        )
        key = (asset.id, transaction.type.value, transaction.quantity, transaction.price, transaction.date.replace(tzinfo=None))
        if key not in existing:
            session.add(
                Transaction(
                    asset_id=asset.id,
                    type=transaction.type,
                    quantity=transaction.quantity,
                    price=transaction.price,
                    date=transaction.date,
                )
            )

    session.commit()
    return len(data.positions), len(data.transactions)
