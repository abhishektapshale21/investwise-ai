"""
stock_scoring.py

Composite Stock Performance Scoring Engine (0-100) combining multi-factor
momentum, long-term returns, risk-adjusted Sharpe performance, fundamentals,
news sentiment, and sector momentum.
"""

from typing import Dict, Any, Optional


DEFAULT_STOCK_WEIGHTS = {
    "momentum": 0.25,
    "long_term_return": 0.20,
    "risk_adjusted_return": 0.15,
    "fundamental": 0.20,
    "news_sentiment": 0.10,
    "sector_strength": 0.10,
}


def calculate_stock_performance_score(
    returns: Dict[str, float],
    fundamental_score: float,
    sentiment_score: float = 0.0,
    sector_strength_score: float = 65.0,
    weights: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    """
    Calculates the 0-100 composite Stock Performance Score using multi-factor weighting.
    """
    w = weights or DEFAULT_STOCK_WEIGHTS

    r_1m = returns.get("return_1m", 0.0)
    r_3m = returns.get("return_3m", 0.0)
    r_6m = returns.get("return_6m", 0.0)
    r_1y = returns.get("return_1y", 0.0)
    cagr_3y = returns.get("cagr_3y", 0.0)
    sharpe = returns.get("sharpe_ratio", 0.0)

    # 1. Momentum Subscore (0-100)
    raw_momentum = (r_1m * 0.25) + (r_3m * 0.35) + (r_6m * 0.40)
    momentum_subscore = max(0.0, min(100.0, 50.0 + raw_momentum * 0.8))

    # 2. Long-term Return Subscore (0-100)
    raw_lt = (r_1y * 0.60) + (cagr_3y * 0.40)
    lt_subscore = max(0.0, min(100.0, 45.0 + raw_lt * 0.7))

    # 3. Risk-adjusted Return Subscore (0-100)
    # Sharpe mapped: 0.0 -> 40, 1.0 -> 65, 2.0 -> 90, > 2.5 -> 100
    risk_adj_subscore = max(0.0, min(100.0, 40.0 + (sharpe * 25.0)))

    # 4. Fundamental Subscore (0-100)
    fund_subscore = max(0.0, min(100.0, fundamental_score))

    # 5. News Sentiment Subscore (0-100)
    # sentiment_score ranges -1.0 to +1.0 -> mapped to 0 to 100
    news_subscore = max(0.0, min(100.0, 50.0 + (sentiment_score * 40.0)))

    # 6. Sector Strength Subscore (0-100)
    sec_subscore = max(0.0, min(100.0, sector_strength_score))

    # Weighted Composite
    composite = (
        w["momentum"] * momentum_subscore
        + w["long_term_return"] * lt_subscore
        + w["risk_adjusted_return"] * risk_adj_subscore
        + w["fundamental"] * fund_subscore
        + w["news_sentiment"] * news_subscore
        + w["sector_strength"] * sec_subscore
    )

    final_score = round(max(5.0, min(99.0, composite)), 1)

    return {
        "overall_performance_score": final_score,
        "momentum_subscore": round(momentum_subscore, 1),
        "long_term_subscore": round(lt_subscore, 1),
        "risk_adjusted_subscore": round(risk_adj_subscore, 1),
        "fundamental_subscore": round(fund_subscore, 1),
        "news_sentiment_subscore": round(news_subscore, 1),
        "sector_strength_subscore": round(sec_subscore, 1),
    }


def generate_stock_ranking_explanation(
    rank: int,
    period: str,
    stock_name: str,
    sector: str,
    return_val: float,
    performance_score: float,
    risk_level: str,
    sharpe_ratio: float,
    momentum_score: float,
    sentiment_label: str = "Positive",
) -> str:
    """
    Generates a clear, deterministic explanation for why the stock achieved its rank.
    """
    period_labels = {
        "1d": "1-day", "1w": "1-week", "1m": "1-month", "3m": "3-month",
        "6m": "6-month", "1y": "1-year", "3y": "3-year", "5y": "5-year",
        "overall": "Overall Multi-Factor", "risk_adjusted": "Risk-Adjusted",
    }
    p_label = period_labels.get(period.lower(), period)

    reasons = []
    if return_val > 0:
        reasons.append(f"delivered an impressive {p_label} return of {return_val:+.1f}%")
    else:
        reasons.append(f"recorded a {p_label} return of {return_val:+.1f}%")

    if performance_score >= 80:
        reasons.append(f"achieved an outstanding composite score of {performance_score:.0f}/100")
    elif performance_score >= 65:
        reasons.append(f"maintained a strong composite score of {performance_score:.0f}/100")

    if sharpe_ratio >= 1.2:
        reasons.append(f"favorable risk-adjusted Sharpe ratio ({sharpe_ratio:.2f})")

    if momentum_score >= 70:
        reasons.append("robust sustained price momentum")

    if sentiment_label in ("Positive", "Very Positive"):
        reasons.append(f"positive {sector} sector sentiment")

    explanation = (
        f"Ranked #{rank} for the {p_label} timeframe because {stock_name} "
        f"{', '.join(reasons[:3])} with a {risk_level.lower()} risk profile."
    )
    return explanation
