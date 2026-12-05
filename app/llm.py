import time

from openai import OpenAI

from app.config import settings


def build_system_prompt(portfolio_data: dict, strategy: str) -> str:
    """Build compact system prompt from portfolio data and strategy."""
    lines = ["Портфель пользователя:"]
    for position in portfolio_data.get("positions", []):
        lines.append(
            f"- {position['symbol']}: {position['quantity']} шт, "
            f"avg {position.get('avg_price', 0):.2f}, "
            f"return {position.get('return', 0):.2f}%, "
            f"share {position.get('share', 0):.2f}%"
        )
    lines.append(f"Стратегия пользователя: {strategy}")
    return "\n".join(lines)


def ask_portfolio(question: str, portfolio_data: dict, strategy: str) -> dict:
    """Ask OpenAI about the portfolio and return answer with metrics."""
    client = OpenAI(api_key=settings.OPENAI_API_KEY)

    start = time.monotonic()
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.3,
        max_tokens=1024,
        messages=[
            {"role": "system", "content": build_system_prompt(portfolio_data, strategy)},
            {"role": "user", "content": question},
        ],
    )
    duration_ms = int((time.monotonic() - start) * 1000)

    usage = response.usage
    return {
        "answer": response.choices[0].message.content,
        "model": response.model,
        "prompt_tokens": usage.prompt_tokens if usage else 0,
        "completion_tokens": usage.completion_tokens if usage else 0,
        "duration_ms": duration_ms,
    }
