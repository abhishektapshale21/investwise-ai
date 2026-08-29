"""
financial_engine.py

The deterministic core of InvestWise AI. Every number shown to the user is
computed here (or in the sibling modules it delegates to). Nothing in this
module calls an LLM and nothing here should ever be replaced or "corrected"
by AI-generated text — the AI layer only explains these numbers in plain
language, it never produces them.

All monetary inputs/outputs are plain floats, assumed to be in the same
currency unit consistently (the reference UI uses INR).
"""

from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# Emergency fund month multipliers by income stability
# ---------------------------------------------------------------------------
EMERGENCY_FUND_MONTHS = {
    "stable": 6,
    "moderately_stable": 9,
    "unstable": 12,
}

# Expected annual return assumptions by risk tolerance (used as sane
# defaults; callers may override with a custom expected_return).
EXPECTED_RETURN_BY_RISK = {
    "conservative": 0.08,
    "moderate": 0.10,
    "aggressive": 0.12,
}


@dataclass
class MonthlySurplusResult:
    total_monthly_income: float
    total_monthly_expenses: float
    total_monthly_emi: float
    monthly_surplus: float


def calculate_monthly_surplus(
    monthly_income: float,
    additional_income: float,
    essential_expenses: float,
    lifestyle_expenses: float,
    total_monthly_emi: float,
) -> MonthlySurplusResult:
    """monthly_surplus = income - expenses - EMI"""
    total_income = max(0.0, monthly_income) + max(0.0, additional_income)
    total_expenses = max(0.0, essential_expenses) + max(0.0, lifestyle_expenses)
    total_emi = max(0.0, total_monthly_emi)

    surplus = total_income - total_expenses - total_emi

    return MonthlySurplusResult(
        total_monthly_income=total_income,
        total_monthly_expenses=total_expenses,
        total_monthly_emi=total_emi,
        monthly_surplus=surplus,
    )


def calculate_savings_rate(monthly_surplus: float, monthly_income: float) -> float:
    """savings_rate = (surplus / income) * 100, safe against division by zero."""
    if monthly_income <= 0:
        return 0.0
    return round((monthly_surplus / monthly_income) * 100, 2)


@dataclass
class EmergencyFundResult:
    emergency_months: int
    emergency_fund_target: float
    current_emergency_fund: float
    emergency_fund_gap: float
    is_adequate: bool


def calculate_emergency_fund(
    essential_monthly_expenses: float,
    income_stability: str,
    current_emergency_fund: float,
    dependents: int = 0,
) -> EmergencyFundResult:
    """
    Emergency fund target = essential_monthly_expenses * months_required.
    Months required scale with income stability, and are bumped up when the
    user has several dependents relying on that income.
    """
    months = EMERGENCY_FUND_MONTHS.get(income_stability, 6)

    # Increase requirement when there are multiple dependents.
    if dependents >= 4:
        months += 3
    elif dependents >= 2:
        months += 1

    target = max(0.0, essential_monthly_expenses) * months
    gap = max(0.0, target - max(0.0, current_emergency_fund))

    return EmergencyFundResult(
        emergency_months=months,
        emergency_fund_target=round(target, 2),
        current_emergency_fund=round(max(0.0, current_emergency_fund), 2),
        emergency_fund_gap=round(gap, 2),
        is_adequate=gap <= 0,
    )


@dataclass
class DebtRatioResult:
    debt_to_income_ratio: float
    classification: str


def calculate_debt_to_income_ratio(total_monthly_emi: float, monthly_income: float) -> DebtRatioResult:
    """debt_to_income_ratio = (EMI / income) * 100, classified into bands."""
    if monthly_income <= 0:
        ratio = 100.0 if total_monthly_emi > 0 else 0.0
    else:
        ratio = round((max(0.0, total_monthly_emi) / monthly_income) * 100, 2)

    if ratio <= 20:
        classification = "Excellent"
    elif ratio <= 35:
        classification = "Good"
    elif ratio <= 50:
        classification = "High"
    else:
        classification = "Dangerous"

    return DebtRatioResult(debt_to_income_ratio=ratio, classification=classification)


def calculate_future_expense(
    current_monthly_expense: float,
    inflation_rate: float,
    years: float,
) -> float:
    """future_value = present_value * (1 + inflation_rate) ** years"""
    years = max(0.0, years)
    return round(max(0.0, current_monthly_expense) * ((1 + inflation_rate) ** years), 2)


@dataclass
class RetirementCorpusResult:
    years_until_retirement: int
    future_monthly_expense: float
    future_annual_expense: float
    retirement_corpus_swr_method: float
    retirement_corpus_25x_method: float
    safe_withdrawal_rate: float


def calculate_retirement_corpus(
    current_age: int,
    retirement_age: int,
    current_monthly_expense: float,
    inflation_rate: float = 0.06,
    safe_withdrawal_rate: float = 0.04,
) -> RetirementCorpusResult:
    """
    Two independent estimation methods are provided so the user can see the
    range rather than a single, falsely-precise number:
      1. Safe Withdrawal Rate (SWR) method: corpus = future_annual_expense / SWR
      2. 25x annual expense rule of thumb (equivalent to a 4% SWR, kept
         separate so a different SWR can be used for method 1 without
         silently changing the classic "25x" heuristic).
    """
    years = max(0, retirement_age - current_age)
    future_monthly = calculate_future_expense(current_monthly_expense, inflation_rate, years)
    future_annual = round(future_monthly * 12, 2)

    swr = safe_withdrawal_rate if safe_withdrawal_rate > 0 else 0.04
    corpus_swr = round(future_annual / swr, 2)
    corpus_25x = round(future_annual * 25, 2)

    return RetirementCorpusResult(
        years_until_retirement=years,
        future_monthly_expense=future_monthly,
        future_annual_expense=future_annual,
        retirement_corpus_swr_method=corpus_swr,
        retirement_corpus_25x_method=corpus_25x,
        safe_withdrawal_rate=swr,
    )


def calculate_required_sip(
    target_amount: float,
    years: float,
    annual_return: float,
    existing_lumpsum: float = 0.0,
) -> float:
    """
    Solves for the monthly SIP (P) required to reach `target_amount` in
    `years`, given `annual_return`, using the future value of an annuity-due
    (SIP contributions made at the start of each month):

        FV = P * (((1 + r)^n - 1) / r) * (1 + r)

    `existing_lumpsum` (money already invested toward this goal) is grown
    forward at the same rate and subtracted from the target before solving.
    """
    months = max(0, round(years * 12))
    monthly_return = annual_return / 12

    if months == 0:
        # Nothing left to invest monthly toward this goal.
        remaining = max(0.0, target_amount - existing_lumpsum)
        return round(remaining, 2)

    # Grow the existing lumpsum forward to the target date.
    if monthly_return == 0:
        future_value_of_lumpsum = existing_lumpsum
    else:
        future_value_of_lumpsum = existing_lumpsum * ((1 + monthly_return) ** months)

    remaining_target = max(0.0, target_amount - future_value_of_lumpsum)

    if remaining_target <= 0:
        return 0.0

    if monthly_return == 0:
        # No growth assumption: simple division across the months.
        required_sip = remaining_target / months
    else:
        annuity_factor = (((1 + monthly_return) ** months) - 1) / monthly_return
        annuity_factor *= (1 + monthly_return)  # annuity-due adjustment
        required_sip = remaining_target / annuity_factor

    return round(max(0.0, required_sip), 2)


def future_value_of_sip(monthly_investment: float, years: float, annual_return: float) -> float:
    """Forward calculation counterpart to calculate_required_sip — useful for the What-If simulator."""
    months = max(0, round(years * 12))
    monthly_return = annual_return / 12

    if months == 0:
        return 0.0

    if monthly_return == 0:
        return round(monthly_investment * months, 2)

    fv = monthly_investment * ((((1 + monthly_return) ** months) - 1) / monthly_return) * (1 + monthly_return)
    return round(fv, 2)


def expected_return_for_risk(risk_tolerance: str) -> float:
    return EXPECTED_RETURN_BY_RISK.get(risk_tolerance, 0.10)
