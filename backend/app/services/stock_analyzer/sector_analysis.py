"""
sector_analysis.py

Aggregates equity performance by industry sector, tracking relative strength and top stocks.
"""

from typing import List, Dict, Any


def analyze_stock_sectors(stocks_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Groups and ranks sectors by performance, breadth, and average score.
    """
    sector_map: Dict[str, Dict[str, Any]] = {}

    for item in stocks_data:
        sector = item.get("sector", "Other")
        if sector not in sector_map:
            sector_map[sector] = {
                "sector_name": sector,
                "stocks": [],
                "returns_1d": [],
                "returns_1m": [],
                "returns_1y": [],
                "performance_scores": [],
            }

        s_entry = sector_map[sector]
        s_entry["stocks"].append(item.get("symbol"))
        s_entry["returns_1d"].append(item.get("return_1d", 0.0))
        s_entry["returns_1m"].append(item.get("return_1m", 0.0))
        s_entry["returns_1y"].append(item.get("return_1y", 0.0))
        s_entry["performance_scores"].append(item.get("overall_performance_score", 50.0))

    results = []
    for sector_name, data in sector_map.items():
        n = len(data["stocks"])
        avg_1d = round(sum(data["returns_1d"]) / n, 2) if n else 0.0
        avg_1m = round(sum(data["returns_1m"]) / n, 2) if n else 0.0
        avg_1y = round(sum(data["returns_1y"]) / n, 2) if n else 0.0
        avg_score = round(sum(data["performance_scores"]) / n, 1) if n else 50.0

        results.append({
            "sector_name": sector_name,
            "stock_count": n,
            "top_constituents": data["stocks"][:4],
            "average_return_1d": avg_1d,
            "average_return_1m": avg_1m,
            "average_return_1y": avg_1y,
            "sector_strength_score": avg_score,
        })

    # Sort by 1-month average return descending
    results.sort(key=lambda x: x["average_return_1m"], reverse=True)
    return results
