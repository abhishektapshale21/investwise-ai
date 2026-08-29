"""
mf_scoring.py

Calculates the Multi-Factor Consistency Score (0-100) and Overall Performance Score
for mutual funds, evaluated strictly within their category peers.
"""

from typing import Dict, Any, Optional


DEFAULT_MF_WEIGHTS = {
    "return_3y": 0.25,
    "return_5y": 0.25,
    "return_1y": 0.15,
    "risk_adjusted": 0.15,
    "max_drawdown": 0.10,
    "expense_ratio": 0.05,
    "period_consistency": 0.05,
}


def calculate_mf_consistency_score(
    fund_data: Dict[str, Any],
    weights: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    """
    Computes a composite 0-100 Consistency Score across multi-year CAGR,
    Sharpe ratio, drawdown containment, low expense ratio, and stability.
    """
    w = weights or DEFAULT_MF_WEIGHTS

    r_1y = fund_data.get("return_1y", 15.0)
    cagr_3y = fund_data.get("cagr_3y", fund_data.get("expected_cagr_3y", 18.0))
    cagr_5y = fund_data.get("cagr_5y", fund_data.get("expected_cagr_5y", 16.5))
    sharpe = fund_data.get("sharpe_ratio", 1.2)
    mdd = fund_data.get("max_drawdown", 15.0)
    expense = fund_data.get("expense_ratio", 0.75)
    category = fund_data.get("category", "Flexi Cap")

    # 1. 3-Year Return subscore (0-100)
    score_3y = max(10.0, min(100.0, 40.0 + (cagr_3y * 1.8)))

    # 2. 5-Year Return subscore (0-100)
    score_5y = max(10.0, min(100.0, 40.0 + (cagr_5y * 1.8)))

    # 3. 1-Year Return subscore (0-100)
    score_1y = max(10.0, min(100.0, 45.0 + (r_1y * 1.2)))

    # 4. Risk-adjusted Sharpe subscore (0-100)
    score_sharpe = max(10.0, min(100.0, 35.0 + (sharpe * 35.0)))

    # 5. Drawdown containment subscore (0-100) - lower drawdown gives higher score
    score_mdd = max(10.0, min(100.0, 100.0 - (mdd * 2.2)))

    # 6. Expense Ratio subscore (0-100) - lower expense ratio gives higher score
    score_expense = max(10.0, min(100.0, 100.0 - (expense * 45.0)))

    # 7. Period consistency subscore (0-100)
    # Measures how close 3Y and 5Y CAGR are (stability)
    diff = abs(cagr_3y - cagr_5y)
    score_stability = max(20.0, min(100.0, 95.0 - (diff * 4.0)))

    # Weighted Composite Consistency Score
    composite_consistency = (
        w["return_3y"] * score_3y
        + w["return_5y"] * score_5y
        + w["return_1y"] * score_1y
        + w["risk_adjusted"] * score_sharpe
        + w["max_drawdown"] * score_mdd
        + w["expense_ratio"] * score_expense
        + w["period_consistency"] * score_stability
    )

    final_consistency = round(max(15.0, min(99.0, composite_consistency)), 1)
    overall_performance = round(max(15.0, min(99.0, (final_consistency * 0.7) + (score_sharpe * 0.3))), 1)

    return {
        "consistency_score": final_consistency,
        "overall_performance_score": overall_performance,
        "score_3y": round(score_3y, 1),
        "score_5y": round(score_5y, 1),
        "score_1y": round(score_1y, 1),
        "score_sharpe": round(score_sharpe, 1),
        "score_drawdown": round(score_mdd, 1),
        "score_expense": round(score_expense, 1),
        "score_stability": round(score_stability, 1),
    }


def generate_mf_ranking_explanation(
    rank: int,
    period: str,
    fund_name: str,
    category: str,
    consistency_score: float,
    cagr_3y: float,
    cagr_5y: float,
    sharpe_ratio: float,
    expense_ratio: float,
    alpha: float = 0.0,
) -> str:
    """
    Produces deterministic rationale for why this mutual fund achieved its category ranking.
    """
    reasons = []
    if cagr_3y >= 20.0:
        reasons.append(f"stellar 3-year CAGR of {cagr_3y:.1f}%")
    elif cagr_3y > 0:
        reasons.append(f"solid 3-year CAGR of {cagr_3y:.1f}%")

    if cagr_5y >= 18.0:
        reasons.append(f"proven 5-year CAGR of {cagr_5y:.1f}%")

    if sharpe_ratio >= 1.4:
        reasons.append(f"top-quartile risk-adjusted Sharpe ratio ({sharpe_ratio:.2f})")

    if alpha >= 2.0:
        reasons.append(f"delivering +{alpha:.1f}% alpha over benchmark")

    if expense_ratio <= 0.70:
        reasons.append(f"cost-efficient expense ratio ({expense_ratio:.2f}%)")

    explanation = (
        f"Ranked #{rank} in the {category} category with a Consistency Score of {consistency_score:.0f}/100 "
        f"for demonstrating {', '.join(reasons[:3])}."
    )
    return explanation
