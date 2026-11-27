# 01.01 — Скелет проекта + Makefile + конфиг

## Результат

Проект запускается: `make install && make run` → `GET /health` возвращает `{"status": "ok"}`.

## Шаги

1. Создать структуру каталогов: `app/`, `app/ui/`, `tests/unit/`, `tests/e2e/`, `docs/sprints/`.
2. `requirements.txt`:
   - fastapi, uvicorn
   - sqlalchemy
   - pydantic-settings
   - openai
   - streamlit
   - plotly
   - httpx
   - pytest
3. `Makefile`:
   - `make install` — создаёт `.venv`, ставит `requirements.txt`.
   - `make run` — поднимает FastAPI (uvicorn, порт 8001) и Streamlit (порт 8501).
4. `app/config.py` — класс `Settings(BaseSettings)`: `OPENAI_API_KEY`, `BROKER_API_URL`, `BROKER_API_TOKEN`.
5. `.env.example` — шаблон с тремя переменными.
6. `app/main.py` — `app = FastAPI()`, `GET /health` → `{"status": "ok"}`.
7. `.gitignore` — `.env`, `.venv/`, `logs/`, `__pycache__/`.

## Критерий готовности

- `make install` завершается без ошибок.
- `curl http://127.0.0.1:8001/health` → `200 {"status": "ok"}`.
- В репо нет `.env`, только `.env.example`.
