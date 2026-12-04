import logging
import os
from contextlib import asynccontextmanager
from logging.handlers import RotatingFileHandler

from fastapi import FastAPI, HTTPException
from sqlalchemy import select

from app import models  # noqa: F401  (регистрирует модели в Base.metadata)
from app.broker import BrokerError, fetch_broker_data, sync_to_db
from app.db import Base, SessionLocal, engine
from app.models import Portfolio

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
