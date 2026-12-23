from app.services.health_score import calculate_financial_health_score


def test_perfect_score():
    result = calculate_financial_health_score(
        emergency_fund_gap=0,
        emergency_fund_target=150000,
        savings_rate=25,
        debt_to_income_ratio=10,
        retirement_readiness_percentage=100,
        investment_categories_with_balance=4,
    )
    assert result.financial_health_score == 100.0
    assert result.financial_health_grade == "Excellent"


def test_critical_score():
    result = calculate_financial_health_score(
        emergency_fund_gap=150000,
        emergency_fund_target=150000,
        savings_rate=0,
        debt_to_income_ratio=60,
        retirement_readiness_percentage=0,
        investment_categories_with_balance=0,
    )
    assert result.financial_health_score == 0.0
    assert result.financial_health_grade == "Critical"
    assert len(result.improvement_actions) > 0


def test_grade_boundaries():
    from app.services.health_score import _grade
    assert _grade(95) == "Excellent"
    assert _grade(80) == "Good"
    assert _grade(65) == "Average"
    assert _grade(45) == "Needs Improvement"
    assert _grade(10) == "Critical"


def test_category_scores_sum_to_total():
    result = calculate_financial_health_score(50000, 150000, 15, 25, 60, 2)
    assert abs(sum(result.category_scores.values()) - result.financial_health_score) < 0.01
