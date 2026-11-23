# Conventions for Code Assistant

Правила генерации кода для проекта `investor`.
Техническое видение — в [spec.md](spec.md). Здесь только правила; информация из spec не дублируется.

## KISS

- Никаких новых зависимостей, слоёв, абстракций, эндпоинтов, полей сверх spec.md.
- Не добавляй функции, «на будущее».
- Если задача требует отступить от spec — остановись и переспроси.

## Архитектура (см. spec.md)

- Streamlit не ходит в БД напрямую — только HTTP к FastAPI.
- `analytics.py` — чистые функции: список/числа на входе, числа на выходе. Без imports БД.
- `llm.py` — одна тонкая обёртка над `openai.chat.completions.create()`.
- `broker.py` — единственный вход данных извне.
- Нет auth, очередей, фоновых задач, микросервисов.

## Код

- Type hints на всех публичных функциях.
- `logger = logging.getLogger(__name__)` — никаких `print`.
- Pydantic-схемы для всех API-контрактов (request/response).
- Ошибки LLM и брокера → читаемое сообщение пользователю, не raw traceback.
- Короткие комментарии только там, где `why` неочевиден. `What` не комментировать.

## Данные

- Модель данных строго по spec.md.
- `avg_price` и `quantity` — считать из `Transaction`, не хранить в `Asset`.
- Не вводить данные вручную — только через `broker.py`.

## Конфигурация

- Все URL и секреты — через `Settings` (pydantic-settings) из `.env`.
- Хардкод ключей/URL в коде запрещён.
- Новую переменную окружения — сразу добавляй в `app/config.py` и в `.env.example`.

## Инфраструктура

- `Makefile` в корне: `make install` создаёт `.venv` и ставит зависимости из `requirements.txt`.
- `.env.example` в корне — шаблон для пользователя.

## Тесты

- Unit: `analytics`, `models` — без БД (in-memory SQLite допустим).
- E2E: через `fastapi.testclient.TestClient`.
- LLM и брокер в тестах изолируются (monkeypatch / fake-endpoint).
- Нет тестов на UI (Streamlit) — только API.
