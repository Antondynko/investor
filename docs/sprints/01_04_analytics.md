# 01.04 — Аналитика (чистые функции)

## Результат

`app/analytics.py` — набор чистых функций расчёта, не зависящих от БД. Unit-тесты покрывают все функции + краевые случаи.

## Шаги

1. `app/analytics.py` — чистые функции (без imports БД, принимают `list[dict]`, возвращают числа/списки):
   - `calc_avg_price(transactions: list[dict]) -> float` — средневзвешенная цена покупки (buy/sell).
   - `calc_quantity(transactions: list[dict]) -> float` — текущее количество (buy +, sell −).
   - `calc_return(current_price: float, avg_price: float) -> float` — доходность в %.
   - `calc_distribution(positions: list[dict]) -> list[dict]` — доля каждого актива в портфеле в %.
   - `calc_portfolio_value(positions: list[dict]) -> float` — общая стоимость портфеля.
2. `tests/unit/test_analytics.py`:
   - каждая функция — 2–3 фикстурных набора.
   - краевые случаи: пустой список, одна сделка, sell > quantity, avg_price = 0.

## Критерий готовности

- `pytest tests/unit/test_analytics.py` — зелёные.
- В `app/analytics.py` нет imports из `app.models` / `app.db` / `sqlalchemy`.
