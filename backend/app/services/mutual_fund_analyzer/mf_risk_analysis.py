"""
mf_risk_analysis.py

Mutual fund risk metrics: NAV volatility, Maximum Drawdown, Sharpe ratio,
Alpha, and Beta relative to benchmark.
"""

from typing import List, Dict, Any
import math


def calculate_nav_volatility(nav_series: List[float]) -> float:
    if len(nav_series) < 2:
        return 0.0

    daily_returns = []
    for i in range(1, len(nav_series)):
        prev = nav_series[i - 1]
        curr = nav_series[i]
        if prev > 0:
            daily_returns.append((curr - prev) / prev)

    if not daily_returns:
        return 0.0

    mean_ret = sum(daily_returns) / len(daily_returns)
    variance = sum((r - mean_ret) ** 2 for r in daily_returns) / (len(daily_returns) - 1 or 1)
    std_dev = math.sqrt(variance) * math.sqrt(252)

    return round(std_dev * 100.0, 2)


def calculate_nav_max_drawdown(nav_series: List[float]) -> float:
    if not nav_series:
        return 0.0

    max_dd = 0.0
    peak = nav_series[0]

    for n in nav_series:
        if n > peak:
            peak = n
        elif peak > 0:
            dd = (peak - n) / peak
            if dd > max_dd:
                max_dd = dd

    return round(max_dd * 100.0, 2)


def calculate_mf_sharpe(annualized_cagr: float, volatility: float, risk_free_rate: float = 6.5) -> float:
    if volatility <= 0:
        return 0.0
    excess = annualized_cagr - risk_free_rate
    return round(excess / volatility, 2)
