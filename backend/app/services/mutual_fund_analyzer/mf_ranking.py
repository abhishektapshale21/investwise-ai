"""
mf_ranking.py

Mutual Fund Ranking Engine: ranks funds within their respective categories
and across standard time horizons with rank change delta tracking.
"""

from typing import List, Dict, Any, Optional
from app.services.mutual_fund_analyzer.mf_scoring import generate_mf_ranking_explanation


def rank_mutual_funds(
    funds_analyzed: List[Dict[str, Any]],
    category_filter: Optional[str] = None,
    period: str = "overall",
    plan_type: str = "Direct",
    option_type: str = "Growth",
    limit: int = 5,
    previous_rankings: Optional[Dict[str, int]] = None,
) -> List[Dict[str, Any]]:
    """
    Ranks funds within their category or across all categories based on the requested criteria.
    """
    filtered = funds_analyzed

    # Plan and Option filtering (default Direct + Growth)
    if plan_type:
        filtered = [f for f in filtered if f.get("plan_type", "").lower() == plan_type.lower()]
    if option_type:
        filtered = [f for f in filtered if f.get("option_type", "").lower() == option_type.lower()]

    # Category filtering
    if category_filter and category_filter.lower() not in ("all", ""):
        cat_clean = category_filter.replace("-", " ").replace("_", " ").lower()
        filtered = [f for f in filtered if f.get("category", "").lower() == cat_clean]

    p = period.lower()

    if p == "1m":
        key_fn = lambda f: f.get("return_1m", 0.0)
    elif p == "3m":
        key_fn = lambda f: f.get("return_3m", 0.0)
    elif p == "6m":
        key_fn = lambda f: f.get("return_6m", 0.0)
    elif p == "1y":
        key_fn = lambda f: f.get("return_1y", 0.0)
    elif p == "3y":
        key_fn = lambda f: f.get("cagr_3y", 0.0)
    elif p == "5y":
        key_fn = lambda f: f.get("cagr_5y", 0.0)
    elif p == "most_consistent":
        key_fn = lambda f: f.get("consistency_score", 50.0)
    elif p == "best_risk_adjusted":
        key_fn = lambda f: (f.get("sharpe_ratio", 1.0) * 30.0) - (f.get("max_drawdown", 15.0) * 0.5)
    else:  # "overall"
        key_fn = lambda f: f.get("overall_performance_score", 50.0)

    sorted_funds = sorted(filtered, key=key_fn, reverse=True)

    ranked_items = []
    prev_map = previous_rankings or {}

    for idx, f in enumerate(sorted_funds[:limit], start=1):
        code = str(f.get("scheme_code"))
        prev_rank = prev_map.get(code)

        if prev_rank is None:
            rank_change = "new"
            rank_delta = 0
            streak_days = 1
        elif prev_rank > idx:
            rank_change = "up"
            rank_delta = prev_rank - idx
            streak_days = f.get("streak_days", 1) + 1
        elif prev_rank < idx:
            rank_change = "down"
            rank_delta = idx - prev_rank
            streak_days = f.get("streak_days", 1) + 1
        else:
            rank_change = "same"
            rank_delta = 0
            streak_days = f.get("streak_days", 1) + 1

        why_ranked = generate_mf_ranking_explanation(
            rank=idx,
            period=p,
            fund_name=f.get("scheme_name", "Fund"),
            category=f.get("category", "Equity"),
            consistency_score=f.get("consistency_score", 75.0),
            cagr_3y=f.get("cagr_3y", 18.0),
            cagr_5y=f.get("cagr_5y", 16.0),
            sharpe_ratio=f.get("sharpe_ratio", 1.2),
            expense_ratio=f.get("expense_ratio", 0.75),
            alpha=f.get("alpha", 2.0),
        )

        ranked_items.append({
            "rank": idx,
            "previous_rank": prev_rank,
            "rank_change": rank_change,
            "rank_delta": rank_delta,
            "streak_days": streak_days,
            "scheme_code": code,
            "scheme_name": f.get("scheme_name"),
            "fund_house": f.get("fund_house"),
            "category": f.get("category"),
            "sub_category": f.get("sub_category"),
            "plan_type": f.get("plan_type"),
            "option_type": f.get("option_type"),
            "current_nav": f.get("current_nav"),
            "nav_date": f.get("nav_date"),
            "aum_cr": f.get("aum_cr"),
            "expense_ratio": f.get("expense_ratio"),
            "benchmark": f.get("benchmark"),
            "risk_level": f.get("risk_level", "High"),
            "selected_period": p,
            "return_1m": f.get("return_1m"),
            "return_3m": f.get("return_3m"),
            "return_6m": f.get("return_6m"),
            "return_1y": f.get("return_1y"),
            "cagr_3y": f.get("cagr_3y"),
            "cagr_5y": f.get("cagr_5y"),
            "volatility": f.get("volatility"),
            "max_drawdown": f.get("max_drawdown"),
            "sharpe_ratio": f.get("sharpe_ratio"),
            "alpha": f.get("alpha"),
            "beta": f.get("beta"),
            "consistency_score": f.get("consistency_score"),
            "overall_performance_score": f.get("overall_performance_score"),
            "why_ranked": why_ranked,
        })

    return ranked_items
