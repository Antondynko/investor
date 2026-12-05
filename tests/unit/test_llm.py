import pytest

import app.llm as llm


class _FakeUsage:
    prompt_tokens = 12
    completion_tokens = 7


class _FakeMessage:
    content = "Держите позицию"


class _FakeChoice:
    message = _FakeMessage()


class _FakeResponse:
    model = "gpt-4o-mini"
    choices = [_FakeChoice()]
    usage = _FakeUsage()


class _FakeCompletions:
    def __init__(self):
        self.captured_kwargs = None

    def create(self, **kwargs):
        self.captured_kwargs = kwargs
        return _FakeResponse()


class _FakeChat:
    def __init__(self):
        self.completions = _FakeCompletions()


class _FakeOpenAI:
    def __init__(self, api_key):
        self.chat = _FakeChat()


def test_build_system_prompt_contains_strategy_and_symbols():
    data = {
        "positions": [
            {"symbol": "AAPL", "quantity": 10.0, "avg_price": 100.0, "return": 5.0, "share": 60.0},
            {"symbol": "MSFT", "quantity": 5.0, "avg_price": 200.0, "return": -3.0, "share": 40.0},
        ]
    }
    prompt = llm.build_system_prompt(data, "Консервативная")
    assert "AAPL" in prompt
    assert "MSFT" in prompt
    assert "Консервативная" in prompt


def test_ask_portfolio_parses_response(monkeypatch):
    fake = _FakeOpenAI(api_key="")
    monkeypatch.setattr(llm, "OpenAI", lambda api_key: fake)

    result = llm.ask_portfolio(
        "Что делать с AAPL?",
        {"positions": [{"symbol": "AAPL", "quantity": 10.0, "avg_price": 100.0, "return": 5.0, "share": 100.0}]},
        "Консервативная",
    )

    assert result["answer"] == "Держите позицию"
    assert result["model"] == "gpt-4o-mini"
    assert result["prompt_tokens"] == 12
    assert result["completion_tokens"] == 7
    assert isinstance(result["duration_ms"], int)
    assert fake.chat.completions.captured_kwargs["model"] == "gpt-4o-mini"
    assert fake.chat.completions.captured_kwargs["temperature"] == 0.3
    assert fake.chat.completions.captured_kwargs["max_tokens"] == 1024
