"""
stock_ranking.py

Stock Ranking Engine calculating Top Performers by timeframe, overall score,
and risk-adjusted criteria with rank delta tracking.
"""

from typing import List, Dict, Any, Optional
from app.services.stock_analyzer.stock_scoring import generate_stock_ranking_explanation


def rank_stocks_by_criterion(
    stocks_analyzed: List[Dict[str, Any]],
    period: str = "overall",
    sector_filter: Optional[str] = None,
    limit: int = 5,
    previous_rankings: Optional[Dict[str, int]] = None,
) -> List[Dict[str, Any]]:
    """
    Ranks a list of analyzed stocks according to the requested timeframe or scoring method.
    Calculates rank deltas (up, down, same, new) and Top 5 streak.
    """
    filtered = stocks_analyzed
    if sector_filter and sector_filter.lower() != "all":
        filtered = [s for s in filtered if s.get("sector", "").lower() == sector_filter.lower()]

    p = period.lower()

    # Determine sort key
    if p == "1d":
        key_fn = lambda s: s.get("return_1d", 0.0)
    elif p == "1w":
        key_fn = lambda s: s.get("return_1w", 0.0)
    elif p == "1m":
        key_fn = lambda s: s.get("return_1m", 0.0)
    elif p == "3m":
        key_fn = lambda s: s.get("return_3m", 0.0)
    elif p == "6m":
        key_fn = lambda s: s.get("return_6m", 0.0)
    elif p == "1y":
        key_fn = lambda s: s.get("return_1y", 0.0)
    elif p == "3y":
        key_fn = lambda s: s.get("cagr_3y", 0.0)
    elif p == "5y":
        key_fn = lambda s: s.get("cagr_5y", 0.0)
    elif p == "risk_adjusted":
        key_fn = lambda s: (s.get("sharpe_ratio", 0.0) * 20.0) + (s.get("overall_performance_score", 50.0) * 0.5)
    else:  # "overall"
        key_fn = lambda s: s.get("overall_performance_score", 50.0)

    # Sort descending
    sorted_stocks = sorted(filtered, key=key_fn, reverse=True)

    ranked_items = []
    prev_map = previous_rankings or {}

    for idx, s in enumerate(sorted_stocks[:limit], start=1):
        sym = s.get("symbol")
        prev_rank = prev_map.get(sym)

        if prev_rank is None:
            rank_change = "new"
            rank_delta = 0
            streak_days = 1
        elif prev_rank > idx:
            rank_change = "up"
            rank_delta = prev_rank - idx
            streak_days = s.get("streak_days", 1) + 1
        elif prev_rank < idx:
            rank_change = "down"
            rank_delta = idx - prev_rank
            streak_days = s.get("streak_days", 1) + 1
        else:
            rank_change = "same"
            rank_delta = 0
            streak_days = s.get("streak_days", 1) + 1

        # Selected period return for display
        return_field_map = {
            "1d": "return_1d", "1w": "return_1w", "1m": "return_1m", "3m": "return_3m",
            "6m": "return_6m", "1y": "return_1y", "3y": "cagr_3y", "5y": "cagr_5y",
            "overall": "return_1m", "risk_adjusted": "return_1y",
        }
        ret_val = s.get(return_field_map.get(p, "return_1m"), 0.0)

        # Generate deterministic reason
        why_ranked = generate_stock_ranking_explanation(
            rank=idx,
            period=p,
            stock_name=s.get("name", sym),
            sector=s.get("sector", "Sector"),
            return_val=ret_val,
            performance_score=s.get("overall_performance_score", 50.0),
            risk_level=s.get("risk_level", "Medium"),
            sharpe_ratio=s.get("sharpe_ratio", 1.0),
            momentum_score=s.get("momentum_score", 50.0),
            sentiment_label=s.get("sentiment_label", "Positive"),
        )

        ranked_items.append({
            "rank": idx,
            "previous_rank": prev_rank,
            "rank_change": rank_change,
            "rank_delta": rank_delta,
            "streak_days": streak_days,
            "symbol": sym,
            "name": s.get("name"),
            "exchange": s.get("exchange", "NSE"),
            "sector": s.get("sector"),
            "market_cap_category": s.get("market_cap_category", "Large Cap"),
            "current_price": s.get("current_price"),
            "previous_close": s.get("previous_close"),
            "selected_period": p,
            "selected_period_return": ret_val,
            "return_1d": s.get("return_1d"),
            "return_1w": s.get("return_1w"),
            "return_1m": s.get("return_1m"),
            "return_6m": s.get("return_6m"),
            "return_1y": s.get("return_1y"),
            "cagr_3y": s.get("cagr_3y"),
            "overall_performance_score": s.get("overall_performance_score"),
            "momentum_score": s.get("momentum_score"),
            "fundamental_score": s.get("fundamental_score"),
            "risk_score": s.get("risk_score"),
            "risk_level": s.get("risk_level"),
            "volatility": s.get("volatility"),
            "sharpe_ratio": s.get("sharpe_ratio"),
            "pe_ratio": s.get("pe_ratio"),
            "pb_ratio": s.get("pb_ratio"),
            "roe_pct": s.get("roe_pct"),
            "market_sentiment": s.get("sentiment_label", "Positive"),
            "why_ranked": why_ranked,
        })

    return ranked_items
