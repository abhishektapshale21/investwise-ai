"""
mf_performance.py

Mutual fund performance analytics: NAV return formulas and CAGR computations.
"""

from typing import List, Dict, Any


def calculate_mf_return(current_nav: float, old_nav: float) -> float:
    """
    ((current_nav - old_nav) / old_nav) * 100
    """
    if old_nav <= 0:
        return 0.0
    return round(((current_nav - old_nav) / old_nav) * 100.0, 2)


def calculate_mf_cagr(ending_nav: float, beginning_nav: float, years: float) -> float:
    """
    CAGR = ((ending_nav / beginning_nav) ** (1 / years) - 1) * 100
    """
    if beginning_nav <= 0 or ending_nav <= 0 or years <= 0:
        return 0.0
    try:
        cagr = ((ending_nav / beginning_nav) ** (1.0 / years) - 1.0) * 100.0
        return round(cagr, 2)
    except Exception:
        return 0.0
