def calc_avg_price(transactions: list[dict]) -> float:
    """Return weighted average buy price."""
    total_qty = 0.0
    total_cost = 0.0
    for t in transactions:
        q = t["quantity"]
        total_qty += q
        total_cost += q * t["price"]
    if total_qty == 0:
        return 0.0
    return total_cost / total_qty


def calc_quantity(transactions: list[dict]) -> float:
    """Return current quantity (buy +, sell -)."""
    total = 0.0
    for t in transactions:
        total += t["quantity"] if t["type"] == "buy" else -t["quantity"]
    return total


def calc_return(current_price: float, avg_price: float) -> float:
    """Return return percent; 0 when avg_price is zero."""
    if avg_price == 0:
        return 0.0
    return (current_price - avg_price) / avg_price * 100


def calc_portfolio_value(positions: list[dict]) -> float:
    """Return total portfolio value."""
    return sum(p["quantity"] * p["last_price"] for p in positions)


def calc_distribution(positions: list[dict]) -> list[dict]:
    """Return asset share percent of total value per position."""
    total = calc_portfolio_value(positions)
    if total == 0:
        return []
    result = []
    for p in positions:
        value = p["quantity"] * p["last_price"]
        result.append(
            {
                "symbol": p["symbol"],
                "share": value / total * 100,
            }
        )
    return result
