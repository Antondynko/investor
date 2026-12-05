import pytest

from app.analytics import (
    calc_avg_price,
    calc_distribution,
    calc_portfolio_value,
    calc_quantity,
    calc_return,
)


class TestCalcAvgPrice:
    def test_empty(self):
        assert calc_avg_price([]) == 0.0

    def test_single(self):
        txs = [{"type": "buy", "quantity": 10.0, "price": 100.0}]
        assert calc_avg_price(txs) == 100.0

    def test_weighted_mixed(self):
        txs = [
            {"type": "buy", "quantity": 10.0, "price": 100.0},
            {"type": "buy", "quantity": 10.0, "price": 200.0},
        ]
        assert calc_avg_price(txs) == 150.0

    def test_mixed_buy_sell(self):
        txs = [
            {"type": "buy", "quantity": 10.0, "price": 100.0},
            {"type": "sell", "quantity": 10.0, "price": 120.0},
        ]
        assert calc_avg_price(txs) == 110.0


class TestCalcQuantity:
    def test_empty(self):
        assert calc_quantity([]) == 0.0

    def test_buy_and_sell(self):
        txs = [
            {"type": "buy", "quantity": 10.0, "price": 100.0},
            {"type": "sell", "quantity": 4.0, "price": 120.0},
        ]
        assert calc_quantity(txs) == 6.0

    def test_sell_more_than_quantity(self):
        txs = [
            {"type": "buy", "quantity": 2.0, "price": 100.0},
            {"type": "sell", "quantity": 5.0, "price": 120.0},
        ]
        assert calc_quantity(txs) == -3.0


class TestCalcReturn:
    def test_positive(self):
        assert calc_return(150.0, 100.0) == 50.0

    def test_negative(self):
        assert calc_return(80.0, 100.0) == -20.0

    def test_zero_avg(self):
        assert calc_return(150.0, 0.0) == 0.0


class TestCalcPortfolioValue:
    def test_empty(self):
        assert calc_portfolio_value([]) == 0.0

    def test_multiple(self):
        positions = [
            {"symbol": "AAPL", "quantity": 10.0, "last_price": 150.0},
            {"symbol": "MSFT", "quantity": 5.0, "last_price": 100.0},
        ]
        assert calc_portfolio_value(positions) == 2000.0


class TestCalcDistribution:
    def test_empty(self):
        assert calc_distribution([]) == []

    def test_weights(self):
        positions = [
            {"symbol": "AAPL", "quantity": 10.0, "last_price": 150.0},
            {"symbol": "MSFT", "quantity": 5.0, "last_price": 100.0},
        ]
        dist = calc_distribution(positions)
        assert dist == [
            {"symbol": "AAPL", "share": 75.0},
            {"symbol": "MSFT", "share": 25.0},
        ]

    def test_zero_total(self):
        positions = [{"symbol": "AAPL", "quantity": 0.0, "last_price": 0.0}]
        assert calc_distribution(positions) == []
