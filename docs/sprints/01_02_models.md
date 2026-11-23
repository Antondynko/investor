# 01.02 — Модели данных + миграции

## Результат

В `investor.db` создаются 4 таблицы. Unit-тесты CRUD + constraints проходят.

## Шаги

1. `app/db.py`:
   - `engine = create_engine("sqlite:///investor.db")`
   - `SessionLocal = sessionmaker(bind=engine)`
   - `Base = declarative_base()`
2. `app/models.py` — 4 модели строго по [spec.md § Модель данных](../spec.md):
   - `Portfolio` (id, name, strategy, created_at)
   - `Asset` (id, portfolio_id FK, symbol, name; UNIQUE(portfolio_id, symbol))
   - `Transaction` (id, asset_id FK, type enum(buy/sell), quantity, price, date)
   - `PricePoint` (id, asset_id FK, date, price; UNIQUE(asset_id, date))
3. `app/main.py` — при старте `Base.metadata.create_all(engine)`.
4. `tests/unit/test_models.py`:
   - in-memory SQLite fixture
   - создание каскадом Portfolio → Asset → Transaction → PricePoint
   - проверка UNIQUE-ограничений (дубли → IntegrityError)
   - проверка FK (Transaction без Asset → ошибка)

## Критерий готовности

- `pytest tests/unit/` — зелёные.
- После старта приложения в `investor.db` присутствуют 4 таблицы.
