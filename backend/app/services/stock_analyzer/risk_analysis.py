"""
risk_analysis.py

Assesses volatility, market beta, drawdown risk, and determines risk classification.
"""

from typing import Dict, Any, List


def evaluate_stock_risk(
    volatility: float,
    max_drawdown: float,
    beta: float = 1.0,
    market_cap_category: str = "Large Cap",
) -> Dict[str, Any]:
    """
    Evaluates risk metrics and returns risk score (0-100) and risk tier.
    """
    risk_score = 45.0

    # Volatility component (annualized std dev)
    if volatility >= 35.0:
        risk_score += 25
    elif volatility >= 25.0:
        risk_score += 15
    elif volatility <= 15.0:
        risk_score -= 15

    # Max Drawdown component
    if max_drawdown >= 35.0:
        risk_score += 20
    elif max_drawdown >= 20.0:
        risk_score += 10
    elif max_drawdown <= 12.0:
        risk_score -= 10

    # Beta component
    if beta >= 1.4:
        risk_score += 15
    elif beta >= 1.1:
        risk_score += 5
    elif beta <= 0.75:
        risk_score -= 10

    # Market Cap Size adjustment
    if market_cap_category == "Small Cap":
        risk_score += 12
    elif market_cap_category == "Mid Cap":
        risk_score += 6

    final_risk_score = round(max(10.0, min(100.0, risk_score)), 1)

    if final_risk_score >= 75:
        risk_level = "Very High"
        suitable_for = ["Aggressive"]
    elif final_risk_score >= 55:
        risk_level = "High"
        suitable_for = ["Moderate", "Aggressive"]
    elif final_risk_score >= 35:
        risk_level = "Medium"
        suitable_for = ["Conservative", "Moderate", "Aggressive"]
    else:
        risk_level = "Low"
        suitable_for = ["Conservative", "Moderate", "Aggressive"]

    return {
        "risk_score": final_risk_score,
        "risk_level": risk_level,
        "volatility_annualized": volatility,
        "max_drawdown_pct": max_drawdown,
        "beta": beta,
        "suitable_risk_profiles": suitable_for,
    }
