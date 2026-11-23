# 01.03 — Брокер-адаптер + endpoint sync

## Результат

`POST /api/sync` ходит к API брокера, парсит JSON, записывает в БД. Повторный sync не дублирует данные.

## Шаги

1. Pydantic-схемы контракта с брокером:
   - `BrokerPosition` (symbol, name, quantity, last_price)
   - `BrokerTransaction` (symbol, type, quantity, price, date)
   - `BrokerData` (positions: list, transactions: list)
2. `app/broker.py`:
   - `fetch_broker_data() -> BrokerData` — GET `BROKER_API_URL`, заголовок `Authorization: Bearer {BROKER_API_TOKEN}`, парсит ответ в `BrokerData`.
   - `sync_to_db(session, data: BrokerData, portfolio_id: int)` — upsert Assets по `(portfolio_id, symbol)`, добавляет Transaction'ы, обновляет PricePoint. Идемпотентно: повторный sync не создаёт дубли.
3. `app/main.py` — `POST /api/sync`:
   - берёт первый портфель (в прототипе один),
   - вызывает `fetch_broker_data()` + `sync_to_db()`,
   - возвращает `{"synced_positions": int, "synced_transactions": int}`.
4. `tests/unit/test_broker.py`:
   - фикстурный JSON → корректный парсинг в `BrokerData`.
   - `sync_to_db` с фейковыми данными: создаёт Assets, Transactions, PricePoint.
   - повторный `sync_to_db` с теми же данными — дублей нет.

## Критерий готовности

- `pytest tests/unit/test_broker.py` — зелёные.
- `POST /api/sync` (с mock-брокером через httpx fixture) → 200, БД заполнена.
- Повторный `POST /api/sync` → дублей нет.
