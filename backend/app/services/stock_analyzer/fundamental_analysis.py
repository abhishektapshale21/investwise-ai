"""
fundamental_analysis.py

Evaluates company fundamentals, valuation ratios, capital efficiency, leverage,
and computes a composite Fundamental Health Score (0-100).
"""

from typing import Dict, Any, List


def evaluate_fundamental_strength(fundamentals: Dict[str, Any]) -> Dict[str, Any]:
    """
    Computes a composite Fundamental Score (0-100) and breakdown metrics.
    """
    pe = fundamentals.get("pe_ratio", 25.0)
    pb = fundamentals.get("pb_ratio", 4.0)
    roe = fundamentals.get("roe_pct", 15.0)
    roce = fundamentals.get("roce_pct", 18.0)
    de = fundamentals.get("debt_to_equity", 0.5)
    rev_growth = fundamentals.get("revenue_growth_pct", 12.0)
    profit_growth = fundamentals.get("profit_growth_pct", 15.0)

    score = 50.0
    strengths = []
    watchpoints = []

    # 1. Profitability & Capital Efficiency (ROE/ROCE) - max +/- 20 pts
    if roe >= 25.0:
        score += 15
        strengths.append(f"Outstanding ROE of {roe}% reflects high capital productivity.")
    elif roe >= 15.0:
        score += 8
        strengths.append(f"Healthy ROE of {roe}%.")
    elif roe < 8.0:
        score -= 10
        watchpoints.append(f"Subdued ROE of {roe}%.")

    if roce >= 25.0:
        score += 8
        strengths.append(f"Robust ROCE of {roce}%.")
    elif roce < 10.0:
        score -= 5

    # 2. Leverage & Solvency (Debt to Equity) - max +/- 15 pts
    if de == 0.0:
        score += 12
        strengths.append("Zero-debt / debt-free balance sheet.")
    elif de <= 0.3:
        score += 8
        strengths.append(f"Low leverage with Debt/Equity of {de}.")
    elif de > 1.8:
        score -= 12
        watchpoints.append(f"Elevated debt-to-equity ratio of {de}.")

    # 3. Growth Trajectory (Revenue & Profit) - max +/- 20 pts
    if profit_growth >= 30.0:
        score += 15
        strengths.append(f"Surging net profit growth of {profit_growth}% YoY.")
    elif profit_growth >= 15.0:
        score += 8
        strengths.append(f"Solid profit growth of {profit_growth}% YoY.")
    elif profit_growth < 0.0:
        score -= 15
        watchpoints.append(f"Contracting profit growth ({profit_growth}% YoY).")

    if rev_growth >= 25.0:
        score += 8
    elif rev_growth < 0.0:
        score -= 8

    # 4. Valuation Context (P/E & P/B)
    if pe > 90.0:
        score -= 8
        watchpoints.append(f"Premium valuation with P/E of {pe}x.")
    elif pe <= 20.0 and profit_growth > 10.0:
        score += 10
        strengths.append(f"Attractive valuation with P/E of {pe}x relative to earnings growth.")

    final_score = round(max(10.0, min(100.0, score)), 1)

    if final_score >= 80:
        grade = "Excellent"
    elif final_score >= 65:
        grade = "Strong"
    elif final_score >= 50:
        grade = "Moderate"
    else:
        grade = "Weak"

    return {
        "fundamental_score": final_score,
        "fundamental_grade": grade,
        "pe_ratio": pe,
        "pb_ratio": pb,
        "roe_pct": roe,
        "roce_pct": roce,
        "debt_to_equity": de,
        "revenue_growth_pct": rev_growth,
        "profit_growth_pct": profit_growth,
        "strengths": strengths[:3],
        "watchpoints": watchpoints[:2],
    }
