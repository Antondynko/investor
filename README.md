# server_investor

Прототип системы учёта инвестиций с аналитикой портфеля и ИИ-помощником.

Стек: Python + FastAPI (API), Streamlit (UI), SQLite через SQLAlchemy, OpenAI (LLM).

## Структура

```
investor/
├── app/
│   ├── main.py        # FastAPI: запуск, эндпоинты
│   ├── analytics.py   # чистые функции расчёта портфеля
│   ├── llm.py         # обёртка над OpenAI
│   ├── broker.py      # адаптер данных брокера
│   ├── config.py      # настройки из .env
│   └── ui/            # Streamlit
├── tests/
│   ├── unit/          # unit-тесты
│   └── e2e/           # e2e через TestClient
├── docs/              # спецификация и планы спринтов
├── Makefile
├── requirements.txt
└── .env               # ключи и URL (gitignored)
```

## Подготовка окружения

Требуется Python 3.15.

Установка зависимостей в виртуальное окружение `.venv`:

```bash
make install
```

На Windows эквивалент:

```powershell
.\install.ps1
```

Скопируйте шаблон конфигурации и заполните значения:

```bash
cp .env.example .env
```

Переменные (см. `app/config.py`):

- `OPENAI_API_KEY` — ключ API OpenAI для LLM-помощника.
- `BROKER_API_URL` — URL API брокера (источник данных портфеля).
- `BROKER_API_TOKEN` — токен доступа к API брокера.

При отсутствии ключей брокер/LLM работать не будут («/api/sync» и «/api/chat» вернут 502).

## Запуск

API-сервер на `http://127.0.0.1:8001`:

```bash
make api
```

UI (Streamlit) на `http://127.0.0.1:8501`:

```bash
make ui
```

Оба процесса сразу:

```bash
make run
```

Также есть PowerShell-скрипт, который поднимает API и UI вместе:

```powershell
.\run.ps1
```

Замечания:

- `make run` запускает API в фоне в рамках одного шелла; при выходе из терминала сервисы завершатся.
- UI обращается к API по `http://127.0.0.1:8001` — оба процесса должны быть запущены одновременно.

## Эндпоинты API

- `GET  /health` — проверка живости.
- `POST /api/sync` — получить данные от брокера и сохранить в БД (идемпотентно).
- `GET  /api/portfolio` — портфель: позиции с расчётом стоимости/доходности.
- `PUT  /api/portfolio` — обновить имя/стратегию портфеля.
- `POST /api/chat` — вопрос к LLM-помощнику с метриками ответа.

## Тестирование

Запуск всех тестов (unit + e2e):

```bash
.venv\Scripts\python.exe -m pytest tests/
```

Требования к тестам:

- Unit-тесты покрывают `analytics`, `models`, `broker`, `llm`.
- E2E идут через `fastapi.testclient.TestClient` и покрывают все эндпоинты API.
- LLM и брокер в тестах изолированы (mock) — внешние вызовы не выполняются.
- UI (Streamlit) тестами не покрывается.

> Примечание: Makefile не содержит цели `test` — используйте `pytest` напрямую.

## Логи

Приложение пишет логи в `logs/app.log` (5 МБ, 2 ротации) и в stdout. Уровень — INFO.
