"""
test_stock_performance.py

Unit tests for stock performance and quantitative metrics calculations.
"""

import pytest
from app.services.stock_analyzer.stock_performance import (
    calculate_return,
    calculate_cagr,
    calculate_volatility,
    calculate_max_drawdown,
    calculate_sharpe_ratio,
    calculate_momentum_score,
    compute_stock_returns_from_history,
)


def test_calculate_return():
    assert calculate_return(120.0, 100.0) == 20.0
    assert calculate_return(80.0, 100.0) == -20.0
    assert calculate_return(100.0, 100.0) == 0.0
    assert calculate_return(100.0, 0.0) == 0.0


def test_calculate_cagr():
    # 100 -> 121 in 2 years = 10% CAGR
    assert calculate_cagr(121.0, 100.0, 2) == 10.0
    # 100 -> 200 in 3 years ~ 25.99% CAGR
    assert calculate_cagr(200.0, 100.0, 3) == pytest.approx(25.99, abs=0.05)
    assert calculate_cagr(0.0, 100.0, 3) == 0.0


def test_calculate_volatility():
    # Flat prices -> 0 volatility
    assert calculate_volatility([100.0, 100.0, 100.0, 100.0]) == 0.0
    # Alternating prices
    vol = calculate_volatility([100.0, 105.0, 98.0, 104.0, 99.0, 106.0])
    assert vol > 0.0


def test_calculate_max_drawdown():
    # Peak at 100, drops to 80 (20% drawdown), recovers to 110, drops to 99 (10% drawdown)
    prices = [100.0, 90.0, 80.0, 105.0, 110.0, 99.0]
    mdd = calculate_max_drawdown(prices)
    assert mdd == 20.0


def test_calculate_sharpe_ratio():
    # 20% return, 10% volatility, 6.5% risk-free rate -> (20 - 6.5) / 10 = 1.35
    sharpe = calculate_sharpe_ratio(20.0, 10.0, risk_free_rate_pct=6.5)
    assert sharpe == 1.35
    assert calculate_sharpe_ratio(10.0, 0.0) == 0.0


def test_calculate_momentum_score():
    score_high = calculate_momentum_score(10.0, 20.0, 30.0, 50.0)
    score_low = calculate_momentum_score(-10.0, -15.0, -20.0, -30.0)
    assert score_high > score_low
    assert 0.0 <= score_high <= 100.0
    assert 0.0 <= score_low <= 100.0


def test_compute_stock_returns_from_history():
    history = [{"date": f"2026-01-{i+1:02d}", "close": 100.0 + i} for i in range(300)]
    res = compute_stock_returns_from_history(history)
    assert "return_1d" in res
    assert "return_1w" in res
    assert "return_1m" in res
    assert "return_1y" in res
    assert "cagr_3y" in res
    assert "volatility" in res
    assert "sharpe_ratio" in res
    assert res["return_1d"] > 0
