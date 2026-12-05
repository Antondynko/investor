import logging
import os
from contextlib import asynccontextmanager
from logging.handlers import RotatingFileHandler

from fastapi import FastAPI, HTTPException
from openai import OpenAIError
from sqlalchemy import select

from app import models  # noqa: F401  (регистрирует модели в Base.metadata)
from app.analytics import calc_avg_price, calc_quantity, calc_return
from app.broker import BrokerError, fetch_broker_data, sync_to_db
from app.db import Base, SessionLocal, engine
from app.llm import ask_portfolio
from app.models import Asset, Portfolio, PricePoint, Transaction
from app.schemas import ChatRequest, ChatResponse, PortfolioUpdate

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    handlers=[
        RotatingFileHandler(os.path.join(LOG_DIR, "app.log"), maxBytes=5_000_000, backupCount=2, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/sync")
def sync() -> dict[str, int]:
    with SessionLocal() as session:
        portfolio = session.scalar(select(Portfolio).order_by(Portfolio.id).limit(1))
        if portfolio is None:
            portfolio = Portfolio(name="Основной", strategy="")
            session.add(portfolio)
            session.commit()
            session.refresh(portfolio)

        try:
            data = fetch_broker_data()
        except BrokerError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

        positions, transactions = sync_to_db(session, data, portfolio.id)
        logger.info("sync: portfolios=%d positions=%d transactions=%d", portfolio.id, positions, transactions)
        return {"synced_positions": positions, "synced_transactions": transactions}


def _portfolio_data(session, portfolio: Portfolio) -> dict:
    transactions_by_asset: dict[int, list[dict]] = {}
    for t in session.scalars(select(Transaction)):
        transactions_by_asset.setdefault(t.asset_id, []).append(
            {"type": t.type.value, "quantity": t.quantity, "price": t.price}
        )

    positions = []
    for asset in session.scalars(select(Asset).where(Asset.portfolio_id == portfolio.id)):
        transactions = transactions_by_asset.get(asset.id, [])
        quantity = calc_quantity(transactions)
        avg_price = calc_avg_price(transactions)
        last_price = session.scalar(
            select(PricePoint.price)
            .where(PricePoint.asset_id == asset.id)
            .order_by(PricePoint.date.desc())
            .limit(1)
        )
        positions.append(
            {
                "symbol": asset.symbol,
                "name": asset.name,
                "quantity": quantity,
                "avg_price": avg_price,
                "last_price": last_price or 0.0,
            }
        )

    total = sum(p["quantity"] * p["last_price"] for p in positions)
    for p in positions:
        p["return"] = calc_return(p["last_price"], p["avg_price"])
        p["share"] = (p["quantity"] * p["last_price"]) / total * 100 if total else 0.0
    return {"positions": positions}


@app.post("/api/chat", response_model=ChatResponse)
def chat(body: ChatRequest) -> ChatResponse:
    with SessionLocal() as session:
        portfolio = session.scalar(select(Portfolio).order_by(Portfolio.id).limit(1))
        if portfolio is None:
            raise HTTPException(status_code=404, detail="Портфель не найден")

        try:
            result = ask_portfolio(body.question, _portfolio_data(session, portfolio), portfolio.strategy)
        except OpenAIError as exc:
            logger.error("llm error: %s", exc)
            raise HTTPException(status_code=502, detail="Не удалось получить ответ от LLM. Попробуйте позже.") from exc

        logger.info(
            "chat: model=%s prompt_tokens=%d completion_tokens=%d duration_ms=%d status=ok",
            result["model"],
            result["prompt_tokens"],
            result["completion_tokens"],
            result["duration_ms"],
        )
        return ChatResponse(**result)


@app.get("/api/portfolio")
def get_portfolio() -> dict:
    with SessionLocal() as session:
        portfolio = session.scalar(select(Portfolio).order_by(Portfolio.id).limit(1))
        if portfolio is None:
            portfolio = Portfolio(name="Основной", strategy="")
            session.add(portfolio)
            session.commit()
            session.refresh(portfolio)

        data = _portfolio_data(session, portfolio)
        return {"name": portfolio.name, "strategy": portfolio.strategy, "positions": data["positions"]}


@app.put("/api/portfolio")
def update_portfolio(body: PortfolioUpdate) -> dict:
    with SessionLocal() as session:
        portfolio = session.scalar(select(Portfolio).order_by(Portfolio.id).limit(1))
        if portfolio is None:
            raise HTTPException(status_code=404, detail="Портфель не найден")
        if body.name is not None:
            portfolio.name = body.name
        if body.strategy is not None:
            portfolio.strategy = body.strategy
        session.commit()
        return {"name": portfolio.name, "strategy": portfolio.strategy}
