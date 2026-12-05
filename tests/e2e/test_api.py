import pytest


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}



def test_sync_stores_positions(client, mock_broker):
    response = client.post("/api/sync")
    assert response.status_code == 200
    assert response.json() == {"synced_positions": 2, "synced_transactions": 1}

    portfolio = client.get("/api/portfolio").json()
    symbols = {p["symbol"] for p in portfolio["positions"]}
    assert symbols == {"AAPL", "MSFT"}


def test_sync_is_idempotent(client, mock_broker):
    first = client.post("/api/sync")
    second = client.post("/api/sync")
    assert first.status_code == 200
    assert second.status_code == 200

    # Повторный sync не создаёт дублей позиций.
    portfolio = client.get("/api/portfolio").json()
    assert len(portfolio["positions"]) == 2


def test_get_portfolio(client, mock_broker):
    client.post("/api/sync")
    response = client.get("/api/portfolio")

    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Основной"
    assert data["strategy"] == ""

    aapl = next(p for p in data["positions"] if p["symbol"] == "AAPL")
    assert aapl["quantity"] == 10.0
    assert aapl["avg_price"] == 140.0
    assert aapl["last_price"] == 150.0
    assert aapl["return"] == pytest.approx(7.142857)


def test_update_portfolio(client):
    client.get("/api/portfolio")  # создаёт портфель по умолчанию

    response = client.put("/api/portfolio", json={"strategy": "Консервативная"})
    assert response.status_code == 200
    assert response.json()["strategy"] == "Консервативная"

    portfolio = client.get("/api/portfolio").json()
    assert portfolio["strategy"] == "Консервативная"


def test_chat(client, mock_broker, mock_llm):
    client.post("/api/sync")
    response = client.post("/api/chat", json={"question": "Что делать с AAPL?"})

    assert response.status_code == 200
    data = response.json()
    assert data["answer"] == "Держите позицию"
    assert data["model"] == "gpt-4o-mini"
    assert data["prompt_tokens"] == 12
    assert data["completion_tokens"] == 7
    assert data["duration_ms"] == 42
