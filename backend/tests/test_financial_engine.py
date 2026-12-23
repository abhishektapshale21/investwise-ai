import pytest

from app.services.financial_engine import (
    calculate_monthly_surplus,
    calculate_savings_rate,
    calculate_emergency_fund,
    calculate_debt_to_income_ratio,
    calculate_future_expense,
    calculate_retirement_corpus,
    calculate_required_sip,
    future_value_of_sip,
)


def test_monthly_surplus_basic():
    result = calculate_monthly_surplus(80000, 0, 25000, 10000, 10000)
    assert result.total_monthly_income == 80000
    assert result.total_monthly_expenses == 35000
    assert result.monthly_surplus == 35000


def test_monthly_surplus_negative():
    result = calculate_monthly_surplus(20000, 0, 15000, 10000, 5000)
    assert result.monthly_surplus == -10000


def test_savings_rate_normal():
    assert calculate_savings_rate(20000, 80000) == 25.0


def test_savings_rate_zero_income_is_safe():
    assert calculate_savings_rate(1000, 0) == 0.0


def test_emergency_fund_stable_income():
    result = calculate_emergency_fund(25000, "stable", 100000, dependents=1)
    assert result.emergency_months == 6
    assert result.emergency_fund_target == 150000
    assert result.emergency_fund_gap == 50000
    assert result.is_adequate is False


def test_emergency_fund_unstable_income_more_dependents():
    result = calculate_emergency_fund(20000, "unstable", 0, dependents=4)
    # 12 base months + 3 for many dependents = 15
    assert result.emergency_months == 15
    assert result.emergency_fund_target == 300000


def test_emergency_fund_adequate():
    result = calculate_emergency_fund(10000, "stable", 100000, dependents=0)
    assert result.emergency_fund_gap == 0
    assert result.is_adequate is True


def test_debt_to_income_ratio_classification():
    assert calculate_debt_to_income_ratio(10000, 80000).classification == "Excellent"
    assert calculate_debt_to_income_ratio(20000, 80000).classification == "Good"
    assert calculate_debt_to_income_ratio(35000, 80000).classification == "High"
    assert calculate_debt_to_income_ratio(50000, 80000).classification == "Dangerous"


def test_debt_to_income_ratio_zero_income():
    result = calculate_debt_to_income_ratio(5000, 0)
    assert result.debt_to_income_ratio == 100.0
    assert result.classification == "Dangerous"


def test_future_expense_inflation():
    # 10000 at 6% inflation for 10 years
    value = calculate_future_expense(10000, 0.06, 10)
    assert value == round(10000 * (1.06 ** 10), 2)


def test_retirement_corpus_methods():
    result = calculate_retirement_corpus(
        current_age=30, retirement_age=60, current_monthly_expense=50000,
        inflation_rate=0.06, safe_withdrawal_rate=0.04,
    )
    assert result.years_until_retirement == 30
    assert result.retirement_corpus_swr_method > 0
    assert result.retirement_corpus_25x_method > 0
    # SWR method (4%) and 25x method should be identical since 1/0.04 == 25
    assert abs(result.retirement_corpus_swr_method - result.retirement_corpus_25x_method) < 1


def test_required_sip_zero_years_returns_remaining_target():
    sip = calculate_required_sip(target_amount=100000, years=0, annual_return=0.1, existing_lumpsum=40000)
    assert sip == 60000


def test_required_sip_positive_and_reasonable():
    sip = calculate_required_sip(target_amount=1000000, years=10, annual_return=0.10)
    assert sip > 0
    # Sanity: investing this SIP for 10 years should approximately reach the target
    fv = future_value_of_sip(sip, 10, 0.10)
    assert abs(fv - 1000000) < 1000


def test_required_sip_handles_zero_return():
    sip = calculate_required_sip(target_amount=120000, years=1, annual_return=0.0)
    assert sip == 10000.0


def test_future_value_of_sip_zero_months():
    assert future_value_of_sip(5000, 0, 0.1) == 0.0
