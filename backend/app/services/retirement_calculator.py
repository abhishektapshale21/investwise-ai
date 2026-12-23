"""
retirement_calculator.py

Combines the raw formulas in financial_engine.py into a single "retirement
readiness" assessment: how close the user's current trajectory gets them to
their inflation-adjusted retirement corpus target.
"""

from dataclasses import dataclass

from app.services.financial_engine import (
    calculate_retirement_corpus,
    calculate_required_sip,
    future_value_of_sip,
    expected_return_for_risk,
)


@dataclass
class RetirementReadinessResult:
    current_age: int
    retirement_age: int
    years_remaining: int
    retirement_corpus_target: float
    current_retirement_investments: float
    projected_corpus_from_existing_investments: float
    projected_corpus_from_planned_sip: float
    current_projected_corpus: float
    retirement_gap: float
    monthly_sip_required: float
    retirement_readiness_percentage: float
    expected_annual_return: float
    inflation_rate: float
    safe_withdrawal_rate: float


def calculate_retirement_readiness(
    current_age: int,
    retirement_age: int,
    current_monthly_expense: float,
    current_retirement_investments: float,
    planned_monthly_sip: float,
    risk_tolerance: str,
    inflation_rate: float = 0.06,
    safe_withdrawal_rate: float = 0.04,
    expected_return: float | None = None,
) -> RetirementReadinessResult:
    corpus_result = calculate_retirement_corpus(
        current_age=current_age,
        retirement_age=retirement_age,
        current_monthly_expense=current_monthly_expense,
        inflation_rate=inflation_rate,
        safe_withdrawal_rate=safe_withdrawal_rate,
    )

    years = corpus_result.years_until_retirement
    annual_return = expected_return if expected_return is not None else expected_return_for_risk(risk_tolerance)
    target = corpus_result.retirement_corpus_swr_method

    # Grow the user's existing retirement-earmarked investments forward.
    monthly_return = annual_return / 12
    months = years * 12
    if months == 0:
        projected_from_existing = current_retirement_investments
    elif monthly_return == 0:
        projected_from_existing = current_retirement_investments
    else:
        projected_from_existing = current_retirement_investments * ((1 + monthly_return) ** months)

    projected_from_sip = future_value_of_sip(planned_monthly_sip, years, annual_return)
    current_projected_corpus = round(projected_from_existing + projected_from_sip, 2)

    gap = round(max(0.0, target - current_projected_corpus), 2)

    required_sip = calculate_required_sip(
        target_amount=target,
        years=years,
        annual_return=annual_return,
        existing_lumpsum=current_retirement_investments,
    )

    if target <= 0:
        readiness_pct = 100.0
    else:
        readiness_pct = round((current_projected_corpus / target) * 100, 2)
    # Cap the displayed percentage at a sensible ceiling so an over-funded
    # plan still reads as "you're in great shape" rather than an absurd number.
    readiness_pct = min(readiness_pct, 200.0)

    return RetirementReadinessResult(
        current_age=current_age,
        retirement_age=retirement_age,
        years_remaining=years,
        retirement_corpus_target=target,
        current_retirement_investments=round(current_retirement_investments, 2),
        projected_corpus_from_existing_investments=round(projected_from_existing, 2),
        projected_corpus_from_planned_sip=projected_from_sip,
        current_projected_corpus=current_projected_corpus,
        retirement_gap=gap,
        monthly_sip_required=required_sip,
        retirement_readiness_percentage=readiness_pct,
        expected_annual_return=annual_return,
        inflation_rate=inflation_rate,
        safe_withdrawal_rate=safe_withdrawal_rate,
    )
