"""
benchmark_service.py

Category benchmark mappings and category return baselines.
"""

from typing import Dict, Any


CATEGORY_BENCHMARKS = {
    "Large Cap": {"benchmark": "NIFTY 100 TRI", "baseline_3y_cagr": 16.5, "baseline_5y_cagr": 15.2},
    "Mid Cap": {"benchmark": "NIFTY Midcap 150 TRI", "baseline_3y_cagr": 24.5, "baseline_5y_cagr": 22.0},
    "Small Cap": {"benchmark": "NIFTY Smallcap 250 TRI", "baseline_3y_cagr": 28.0, "baseline_5y_cagr": 26.5},
    "Flexi Cap": {"benchmark": "NIFTY 500 TRI", "baseline_3y_cagr": 19.5, "baseline_5y_cagr": 18.0},
    "Index Fund": {"benchmark": "NIFTY 50 TRI", "baseline_3y_cagr": 16.0, "baseline_5y_cagr": 16.5},
    "ELSS": {"benchmark": "NIFTY 500 TRI", "baseline_3y_cagr": 19.2, "baseline_5y_cagr": 18.4},
    "Hybrid": {"benchmark": "CRISIL Hybrid 35+65 Aggressive Index", "baseline_3y_cagr": 16.8, "baseline_5y_cagr": 15.5},
    "Debt": {"benchmark": "CRISIL Corporate Bond Index", "baseline_3y_cagr": 7.2, "baseline_5y_cagr": 7.0},
}


def get_category_benchmark(category: str) -> Dict[str, Any]:
    return CATEGORY_BENCHMARKS.get(category, {
        "benchmark": "NIFTY 500 TRI",
        "baseline_3y_cagr": 18.0,
        "baseline_5y_cagr": 16.5,
    })
