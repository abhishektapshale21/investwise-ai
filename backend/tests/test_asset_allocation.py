from app.services.asset_allocation import calculate_asset_allocation


def test_base_allocation_moderate_no_adjustments():
    result = calculate_asset_allocation(
        risk_tolerance="moderate",
        monthly_investable_amount=30000,
        age=30,
        years_until_retirement=20,
        dependents=0,
        debt_to_income_ratio=10,
        emergency_fund_adequate=True,
    )
    assert result.percentages["equity"] == 60
    assert sum(result.percentages.values()) == 100
    assert result.monthly_amounts["equity"] == 18000


def test_insufficient_emergency_fund_reduces_equity():
    baseline = calculate_asset_allocation("moderate", 30000, 30, 20, 0, 10, True)
    reduced = calculate_asset_allocation("moderate", 30000, 30, 20, 0, 10, False)
    assert reduced.percentages["equity"] < baseline.percentages["equity"]
    assert len(reduced.adjustments_applied) > 0


def test_near_retirement_reduces_equity():
    result = calculate_asset_allocation("aggressive", 30000, 55, 5, 0, 10, True)
    baseline = calculate_asset_allocation("aggressive", 30000, 35, 30, 0, 10, True)
    assert result.percentages["equity"] < baseline.percentages["equity"]


def test_high_debt_ratio_reduces_equity():
    result = calculate_asset_allocation("aggressive", 30000, 30, 20, 0, 60, True)
    baseline = calculate_asset_allocation("aggressive", 30000, 30, 20, 0, 10, True)
    assert result.percentages["equity"] < baseline.percentages["equity"]


def test_percentages_always_sum_to_100():
    result = calculate_asset_allocation("conservative", 10000, 55, 3, 5, 70, False)
    assert abs(sum(result.percentages.values()) - 100) < 0.5


def test_monthly_amounts_scale_with_investable_amount():
    result = calculate_asset_allocation("moderate", 0, 30, 20, 0, 10, True)
    assert all(v == 0 for v in result.monthly_amounts.values())
