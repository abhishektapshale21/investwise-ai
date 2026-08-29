"""
health_score.py

Produces a 0-100 financial health score across five 20-point categories:
Emergency Fund, Savings Rate, Debt Management, Retirement Readiness, and
Diversification. Purely rule-based — no AI involved.
"""

from dataclasses import dataclass, field


def _grade(score: float) -> str:
    if score >= 90:
        return "Excellent"
    if score >= 75:
        return "Good"
    if score >= 60:
        return "Average"
    if score >= 40:
        return "Needs Improvement"
    return "Critical"


@dataclass
class HealthScoreResult:
    financial_health_score: float
    financial_health_grade: str
    category_scores: dict
    strengths: list
    weaknesses: list
    improvement_actions: list


def _score_emergency_fund(gap: float, target: float) -> float:
    if target <= 0:
        return 20.0
    coverage = max(0.0, 1 - (gap / target))
    return round(coverage * 20, 2)


def _score_savings_rate(savings_rate: float) -> float:
    # 20%+ savings rate earns full marks; scaled linearly below that; 0 or
    # negative surplus scores 0.
    if savings_rate <= 0:
        return 0.0
    return round(min(20.0, (savings_rate / 20) * 20), 2)


def _score_debt_management(dti_ratio: float) -> float:
    if dti_ratio <= 20:
        return 20.0
    if dti_ratio <= 35:
        return 15.0
    if dti_ratio <= 50:
        return 8.0
    return 0.0


def _score_retirement_readiness(readiness_pct: float) -> float:
    return round(min(20.0, (min(readiness_pct, 100) / 100) * 20), 2)


def _score_diversification(investment_categories_with_balance: int) -> float:
    # Full marks for holding 4+ distinct asset categories (e.g. equity, debt,
    # gold, cash-equivalents); scaled down for concentration in 1-2 buckets.
    capped = min(4, investment_categories_with_balance)
    return round((capped / 4) * 20, 2)


def calculate_financial_health_score(
    emergency_fund_gap: float,
    emergency_fund_target: float,
    savings_rate: float,
    debt_to_income_ratio: float,
    retirement_readiness_percentage: float,
    investment_categories_with_balance: int,
) -> HealthScoreResult:
    ef_score = _score_emergency_fund(emergency_fund_gap, emergency_fund_target)
    sr_score = _score_savings_rate(savings_rate)
    debt_score = _score_debt_management(debt_to_income_ratio)
    retirement_score = _score_retirement_readiness(retirement_readiness_percentage)
    diversification_score = _score_diversification(investment_categories_with_balance)

    category_scores = {
        "emergency_fund": ef_score,
        "savings_rate": sr_score,
        "debt_management": debt_score,
        "retirement_readiness": retirement_score,
        "diversification": diversification_score,
    }

    total = round(sum(category_scores.values()), 2)

    strengths = []
    weaknesses = []
    improvement_actions = []

    labels = {
        "emergency_fund": "Emergency fund coverage",
        "savings_rate": "Savings rate",
        "debt_management": "Debt management",
        "retirement_readiness": "Retirement readiness",
        "diversification": "Portfolio diversification",
    }

    for key, score in category_scores.items():
        if score >= 16:
            strengths.append(f"{labels[key]} is strong ({score}/20).")
        elif score <= 10:
            weaknesses.append(f"{labels[key]} needs attention ({score}/20).")

    if ef_score <= 10:
        improvement_actions.append("Prioritize building your emergency fund before increasing investment risk.")
    if sr_score <= 10:
        improvement_actions.append("Look for ways to reduce discretionary expenses to raise your savings rate.")
    if debt_score <= 10:
        improvement_actions.append("Focus on paying down high-EMI or high-interest debt to lower your debt-to-income ratio.")
    if retirement_score <= 10:
        improvement_actions.append("Increase your monthly retirement SIP to close the retirement funding gap.")
    if diversification_score <= 10:
        improvement_actions.append("Diversify savings across equity, debt, and gold instead of concentrating in one asset class.")

    if not improvement_actions:
        improvement_actions.append("Maintain your current habits and review your plan periodically as circumstances change.")

    return HealthScoreResult(
        financial_health_score=total,
        financial_health_grade=_grade(total),
        category_scores=category_scores,
        strengths=strengths,
        weaknesses=weaknesses,
        improvement_actions=improvement_actions,
    )
