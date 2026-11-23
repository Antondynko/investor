# Техническое видение

Прототип системы учёта инвестиций с аналитикой портфеля и ИИ-помощником.
Принцип: KISS — только необходимое для проверки идеи.

## Технологии

| Слой | Технология |
|---|---|
| Язык | Python 3.15 |
| БД | SQLite (через SQLAlchemy) |
| Backend | FastAPI |
| Frontend | Streamlit |
| LLM | OpenAI (GPT-4o mini), `openai` SDK |
| Чарты | plotly |
| Конфиг | `.env` + `pydantic-settings` |
| Тесты | pytest + httpx (e2e через TestClient) |

## Структура

```
investor/
├── app/
│   ├── main.py          # FastAPI: запуск, роутинг
│   ├── db.py            # engine, Session, Base
│   ├── models.py        # SQLAlchemy-модели
│   ├── analytics.py     # расчёты: доходность, распределение
│   ├── llm.py           # промпты + вызов OpenAI
│   └── broker.py        # адаптер: JSON брокера → модели
│   └── ui/
│       ├── main.py      # Streamlit: точка входа
│       ├── portfolio.py # страница портфеля
│       └── chat.py      # страница ИИ-помощника
├── tests/
│   ├── unit/            # unit-тесты: analytics, models
│   └── e2e/             # e2e через TestClient
├── .env                 # API-ключ и параметры (gitignored)
├── requirements.txt
└── docs/
    ├── idea.md
    └── spec.md
```

## Архитектура

Один процесс, два слоя доступа к одному ядру:

```
Streamlit (UI) ──HTTP──► FastAPI (API) ──► analytics / models / db
                              │
                              ├─────────► llm.py (OpenAI)
                              │
                              └─────────► broker.py ──GET──► API брокера
```

- FastAPI — единственный источник бизнес-логики и доступа к БД.
- Streamlit вызывает API по HTTP (локально, `http://127.0.0.1:8000`).
- `analytics.py` — чистые функции расчёта, не зависят от БД. Принимают списки, возвращают числа.
- `llm.py` — тонкая обёртка над `openai.chat.completions.create()`. Формирует промпт с данными портфеля, возвращает текст.
- Нет аутентификации, очередей, микросервисов.
- `broker.py` — адаптер под одного брокера. Наш сервер ходит GET-запросом к API брокера (токен в `.env`), парсит JSON (позиции + сделки), сохраняет синхронно.

## Модель данных

```
Portfolio
├── id: int PK
├── name: str
├── strategy: text       # стратегия пользователя, задаётся вручную
└── created_at: datetime

Asset
├── id: int PK
├── portfolio_id: FK → Portfolio
├── symbol: str
├── name: str
└── UNIQUE(portfolio_id, symbol)

Transaction
├── id: int PK
├── asset_id: FK → Asset
├── type: enum (buy, sell)
├── quantity: float
├── price: float
└── date: datetime

PricePoint
├── id: int PK
├── asset_id: FK → Asset
├── date: date
├── price: float
└── UNIQUE(asset_id, date)
```

- `avg_price` и `quantity` в Asset не храним — агрегируются из Transactions.
- Текущая стоимость = `quantity * последняя PricePoint.price`.
- Доходность = `(current_price - avg_price) / avg_price * 100`.
- Нет ручного ввода сделок. Все данные приходят от брокера.

## Сценарий работы

**1. Обновление данных (основной сценарий):**
- Кнопка «Обновить данные» в UI → FastAPI ходит GET к API брокера → парсит позиции и последние сделки → создаёт/обновляет Assets, Transactions, PricePoint'ы.
- В UI отображаются: позиции, стоимость, доходность, распределение (pie-chart).

**2. ИИ-помощник:**
- System-промпт содержит: данные о сделках пользователя + стратегию (поле `Portfolio.strategy`).
- LLM даёт рекомендации по сделкам: ребалансировка, диверсификация — в соответствии со стратегией.
- Стратегия задаётся вручную в UI (текстовое поле на странице портфеля).

**3. Настройка:**
- Создание портфеля (имя + стратегия).
- Токен брокера и API-ключ LLM — в `.env`."}]

## Логгирование

Стандартный `logging` Python, без сторонних библиотек.

- Инициализация в `app/main.py`: `logging.basicConfig(level=INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")` + `RotatingFileHandler` → `logs/app.log` (5 МБ, 2 бэкапа).
- Модульный логгер: `logger = logging.getLogger(__name__)`.
- Что логируем: запросы к LLM (model, токены, длительность), ошибки с traceback, операции записи в БД.

## Работа с LLM

- Модуль `app/llm.py`, одна функция `ask_portfolio(question: str, portfolio_data: dict) -> str`.
- Контекст: текущие позиции, доходности, распределение — компактный текст в system-промпт.
- Модель: `gpt-4o-mini`, `temperature=0.3`, `max_tokens=1024`.
- Без стриминга, без RAG, без ретраев. One-shot: запрос → полный ответ.
- Ошибка (timeout, rate-limit) → текстовое сообщение об ошибке пользователю.

## Мониторинг LLM

- Каждый вызов логируется: `model`, `prompt_tokens`, `completion_tokens`, `duration_ms`, `status`.
- В UI под ответом отображаются: модель, токены, длительность.
- Без отдельного мониторинг-стека (Prometheus, Grafana, алерты).

## Подход к конфигурированию

- Один файл `.env` в корне проекта (gitignored).
- Библиотека: `pydantic-settings` → класс `Settings` в `app/config.py`.
- Переменные:
  - `OPENAI_API_KEY`
  - `BROKER_API_URL`
  - `BROKER_API_TOKEN`
