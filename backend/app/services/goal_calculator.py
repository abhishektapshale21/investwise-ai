"""
goal_calculator.py

Turns each user-declared financial goal into an inflation-adjusted target and
the monthly SIP required to reach it, using the risk-appropriate expected
return. Also aggregates across all goals to show total required investment
and highlights any funding shortfall against the user's monthly surplus.
"""

from dataclasses import dataclass
from datetime import date
from typing import Optional

from app.services.financial_engine import calculate_required_sip, expected_return_for_risk


@dataclass
class GoalCalculationResult:
    goal_id: Optional[int]
    name: str
    goal_type: str
    priority: str
    years_remaining: float
    original_target_amount: float
    inflation_adjusted_target: float
    expected_annual_return: float
    required_monthly_sip: float


def calculate_goal_sip(
    name: str,
    goal_type: str,
    target_amount: float,
    target_date: date,
    priority: str,
    risk_tolerance: str,
    today: date,
    inflation_rate: float = 0.06,
    goal_id: Optional[int] = None,
    existing_allocation: float = 0.0,
) -> GoalCalculationResult:
    days_remaining = max(0, (target_date - today).days)
    years_remaining = round(days_remaining / 365.25, 2)

    # Short-term goals (<3 years) shouldn't assume equity-like returns
    # regardless of the user's stated risk tolerance — capital preservation
    # matters more as the target date approaches.
    if years_remaining < 3:
        annual_return = 0.06
    else:
        annual_return = expected_return_for_risk(risk_tolerance)

    inflation_adjusted_target = round(target_amount * ((1 + inflation_rate) ** years_remaining), 2)

    required_sip = calculate_required_sip(
        target_amount=inflation_adjusted_target,
        years=years_remaining,
        annual_return=annual_return,
        existing_lumpsum=existing_allocation,
    )

    return GoalCalculationResult(
        goal_id=goal_id,
        name=name,
        goal_type=goal_type,
        priority=priority,
        years_remaining=years_remaining,
        original_target_amount=round(target_amount, 2),
        inflation_adjusted_target=inflation_adjusted_target,
        expected_annual_return=annual_return,
        required_monthly_sip=required_sip,
    )


def aggregate_goal_requirements(goal_results: list[GoalCalculationResult]) -> dict:
    total_required_sip = round(sum(g.required_monthly_sip for g in goal_results), 2)
    by_priority = {"high": 0.0, "medium": 0.0, "low": 0.0}
    for g in goal_results:
        by_priority[g.priority] = round(by_priority.get(g.priority, 0.0) + g.required_monthly_sip, 2)

    return {
        "total_required_monthly_sip": total_required_sip,
        "required_sip_by_priority": by_priority,
    }
