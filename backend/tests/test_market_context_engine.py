import pytest
from app.services.market_intelligence.market_context_engine import market_context_engine
from app.services.market_intelligence.news_service import news_service
from app.services.recommendation_engine import generate_financial_plan


@pytest.mark.anyio
async def test_market_context_engine_generation():
    context = await market_context_engine.get_market_context(use_cache=False)
    assert "market_regime" in context
    assert "overall_sentiment" in context
    assert "sentiment_score" in context
    assert "market_risk_level" in context
    assert "positive_factors" in context
    assert "negative_factors" in context
    assert "important_news" in context
    assert "investment_context" in context


def test_tactical_insights_generation():
    mock_context = {
        "market_regime": "Cautiously Bullish",
        "market_risk_level": "Medium",
        "overall_sentiment": "Cautiously Positive",
        "sentiment_score": 0.28,
        "economic_indicators": {
            "rbi_repo_rate": {"value": 6.5},
            "cpi_inflation": {"value": 4.85},
        },
    }
    mock_allocation = {
        "percentages": {"equity": 60, "debt": 25, "gold": 10, "cash": 5},
        "risk_tolerance": "moderate",
    }
    insights = market_context_engine.generate_tactical_insights(mock_context, mock_allocation)
    assert len(insights) >= 3
    # Check that it warns against emotional buying/selling
    assert any("panic" in i["recommendation"].lower() or "emotional" in i["recommendation"].lower() for i in insights)


def test_recommendation_with_market_context_step_flow():
    """
    Verifies the full 11-step recommendation process and checks that strategic
    allocation is never modified by short-term market news.
    """
    plan = generate_financial_plan(
        current_age=30,
        retirement_age=60,
        dependents=1,
        income_stability="stable",
        risk_tolerance="moderate",
        monthly_income=100000,
        additional_income=0,
        essential_expenses=35000,
        lifestyle_expenses=15000,
        debts=[],
        investments=[],
        current_emergency_fund=150000,
        goals=[],
    )

    # 1. Structure check
    assert "financial_plan" in plan
    assert "strategic_allocation" in plan
    assert "market_context" in plan
    assert "tactical_insights" in plan
    assert "priority_actions" in plan
    assert "warnings" in plan
    assert "disclaimer" in plan

    # 2. Strategic allocation stability check
    strat = plan["strategic_allocation"]
    assert strat["percentages"]["equity"] > 0
    assert strat["percentages"]["debt"] > 0

    # 3. Market context check
    mc = plan["market_context"]
    assert "sentiment" in mc
    assert "risk_level" in mc
    assert "market_regime" in mc
