from datetime import date

from app.services.recommendation_engine import generate_financial_plan


def _base_kwargs(**overrides):
    kwargs = dict(
        current_age=25,
        retirement_age=60,
        dependents=2,
        income_stability="stable",
        risk_tolerance="moderate",
        monthly_income=80000,
        additional_income=0,
        essential_expenses=25000,
        lifestyle_expenses=10000,
        debts=[{"debt_type": "home_loan", "emi_amount": 10000, "outstanding_amount": 1200000, "interest_rate": 8.5}],
        investments=[
            {"category": "mutual_fund", "amount": 250000},
            {"category": "ppf_epf", "amount": 150000},
        ],
        current_emergency_fund=100000,
        goals=[
            {
                "id": 1, "goal_type": "house", "name": "Buy a House",
                "target_amount": 5000000, "target_date": date(2031, 1, 1), "priority": "high",
            }
        ],
        today=date(2026, 1, 1),
    )
    kwargs.update(overrides)
    return kwargs


def test_generate_plan_structure():
    plan = generate_financial_plan(**_base_kwargs())
    required_keys = {
        "financial_summary", "emergency_fund_recommendation", "debt_recommendation",
        "retirement_recommendation", "investment_allocation", "goal_recommendations",
        "priority_actions", "warnings", "positive_insights", "disclaimer",
        "financial_health_score", "funding_gap_analysis",
    }
    assert required_keys.issubset(plan.keys())
    assert plan["financial_summary"]["monthly_surplus"] == 35000


def test_negative_surplus_triggers_critical_warning():
    plan = generate_financial_plan(**_base_kwargs(monthly_income=30000, essential_expenses=25000, lifestyle_expenses=10000))
    assert plan["financial_summary"]["monthly_surplus"] < 0
    assert plan["priority_actions"][0]["priority"] == "Critical"
    assert any("surplus" in w.lower() for w in plan["warnings"])


def test_high_interest_debt_flags_warning():
    plan = generate_financial_plan(**_base_kwargs(debts=[
        {"debt_type": "credit_card", "emi_amount": 5000, "outstanding_amount": 80000, "interest_rate": 36},
    ]))
    assert plan["debt_recommendation"]["high_interest_debt_present"] is True
    assert any("high-interest" in w.lower() for w in plan["warnings"])


def test_disclaimer_always_present():
    plan = generate_financial_plan(**_base_kwargs())
    assert "educational" in plan["disclaimer"].lower()
    assert "not personalized advice" in plan["disclaimer"].lower()


def test_goal_recommendations_include_inflation_adjustment():
    plan = generate_financial_plan(**_base_kwargs())
    goal = plan["goal_recommendations"][0]
    assert goal["inflation_adjusted_target"] >= goal["original_target_amount"]
    assert goal["required_monthly_sip"] >= 0


def test_funding_gap_detected_when_goals_exceed_surplus():
    plan = generate_financial_plan(**_base_kwargs(
        goals=[
            {"id": 1, "goal_type": "house", "name": "Buy a House", "target_amount": 20000000,
             "target_date": date(2028, 1, 1), "priority": "high"},
            {"id": 2, "goal_type": "car", "name": "Buy a Car", "target_amount": 3000000,
             "target_date": date(2027, 1, 1), "priority": "medium"},
        ]
    ))
    assert plan["funding_gap_analysis"]["funding_gap"] > 0
    assert plan["funding_gap_analysis"]["is_fully_funded"] is False
    assert any("shortfall" in a["title"].lower() for a in plan["priority_actions"])
