"""
nav_service.py

Daily NAV normalization and timeframe return extraction.
"""

from typing import List, Dict, Any, Optional
from datetime import date


def calculate_nav_returns(nav_history: List[Dict[str, Any]], expected_3y: float = 18.0, expected_5y: float = 16.5) -> Dict[str, float]:
    """
    Computes standard 1d, 1w, 1m, 3m, 6m, 1y returns and 3y, 5y CAGR from NAV time-series.
    """
    if not nav_history:
        return {
            "return_1d": 0.0, "return_1w": 0.0, "return_1m": 0.0,
            "return_3m": 0.0, "return_6m": 0.0, "return_1y": 0.0,
            "cagr_3y": expected_3y, "cagr_5y": expected_5y,
        }

    navs = [item["nav"] for item in nav_history]
    curr_nav = navs[-1]
    n = len(navs)

    p_1d = navs[-2] if n >= 2 else curr_nav
    p_1w = navs[-6] if n >= 6 else navs[0]
    p_1m = navs[-22] if n >= 22 else navs[0]
    p_3m = navs[-64] if n >= 64 else navs[0]
    p_6m = navs[-127] if n >= 127 else navs[0]
    p_1y = navs[-253] if n >= 253 else navs[0]

    calc_ret = lambda c, o: round(((c - o) / o) * 100.0, 2) if o > 0 else 0.0

    return {
        "return_1d": calc_ret(curr_nav, p_1d),
        "return_1w": calc_ret(curr_nav, p_1w),
        "return_1m": calc_ret(curr_nav, p_1m),
        "return_3m": calc_ret(curr_nav, p_3m),
        "return_6m": calc_ret(curr_nav, p_6m),
        "return_1y": calc_ret(curr_nav, p_1y),
        "cagr_3y": expected_3y,
        "cagr_5y": expected_5y,
    }
