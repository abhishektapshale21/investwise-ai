"""
test_stock_scoring_and_ranking.py

Unit tests for stock composite scoring, fundamental strength, risk evaluation, and ranking engine.
"""

import pytest
from app.services.stock_analyzer.fundamental_analysis import evaluate_fundamental_strength
from app.services.stock_analyzer.risk_analysis import evaluate_stock_risk
from app.services.stock_analyzer.stock_scoring import (
    calculate_stock_performance_score,
    generate_stock_ranking_explanation,
)
from app.services.stock_analyzer.stock_ranking import rank_stocks_by_criterion


def test_evaluate_fundamental_strength():
    strong_fund = {
        "pe_ratio": 22.0, "pb_ratio": 3.5, "roe_pct": 28.0, "roce_pct": 32.0,
        "debt_to_equity": 0.0, "revenue_growth_pct": 20.0, "profit_growth_pct": 35.0,
    }
    eval_res = evaluate_fundamental_strength(strong_fund)
    assert eval_res["fundamental_score"] >= 80.0
    assert eval_res["fundamental_grade"] in ("Excellent", "Strong")
    assert len(eval_res["strengths"]) > 0


def test_evaluate_stock_risk():
    low_risk = evaluate_stock_risk(volatility=12.0, max_drawdown=10.0, beta=0.7, market_cap_category="Large Cap")
    assert low_risk["risk_level"] in ("Low", "Medium")

    high_risk = evaluate_stock_risk(volatility=40.0, max_drawdown=38.0, beta=1.8, market_cap_category="Small Cap")
    assert high_risk["risk_level"] in ("High", "Very High")


def test_calculate_stock_performance_score():
    returns = {
        "return_1m": 8.5, "return_3m": 18.2, "return_6m": 26.4,
        "return_1y": 42.0, "cagr_3y": 28.0, "sharpe_ratio": 1.6,
    }
    score_res = calculate_stock_performance_score(
        returns=returns,
        fundamental_score=85.0,
        sentiment_score=0.4,
        sector_strength_score=75.0,
    )
    assert "overall_performance_score" in score_res
    assert 50.0 <= score_res["overall_performance_score"] <= 100.0
    assert "momentum_subscore" in score_res
    assert "fundamental_subscore" in score_res


def test_generate_stock_ranking_explanation():
    explanation = generate_stock_ranking_explanation(
        rank=1,
        period="1m",
        stock_name="Trent Ltd",
        sector="Retail",
        return_val=18.5,
        performance_score=88.0,
        risk_level="Medium",
        sharpe_ratio=1.65,
        momentum_score=85.0,
    )
    assert "Ranked #1" in explanation
    assert "Trent Ltd" in explanation
    assert "18.5%" in explanation


def test_rank_stocks_by_criterion():
    sample_stocks = [
        {
            "symbol": "AAA", "name": "Alpha Ltd", "sector": "IT",
            "return_1d": 1.2, "return_1m": 15.0, "return_1y": 40.0,
            "overall_performance_score": 85.0, "sharpe_ratio": 1.5,
            "risk_level": "Medium",
        },
        {
            "symbol": "BBB", "name": "Beta Ltd", "sector": "Banking",
            "return_1d": 3.5, "return_1m": 8.0, "return_1y": 25.0,
            "overall_performance_score": 78.0, "sharpe_ratio": 1.2,
            "risk_level": "Low",
        },
        {
            "symbol": "CCC", "name": "Gamma Ltd", "sector": "IT",
            "return_1d": -0.5, "return_1m": 22.0, "return_1y": 55.0,
            "overall_performance_score": 92.0, "sharpe_ratio": 1.8,
            "risk_level": "High",
        },
    ]

    # Rank by 1m return
    ranked_1m = rank_stocks_by_criterion(sample_stocks, period="1m", limit=3)
    assert ranked_1m[0]["symbol"] == "CCC"
    assert ranked_1m[1]["symbol"] == "AAA"
    assert ranked_1m[2]["symbol"] == "BBB"

    # Rank by overall score with previous ranking tracking
    prev_ranks = {"CCC": 2, "AAA": 1}
    ranked_overall = rank_stocks_by_criterion(sample_stocks, period="overall", previous_rankings=prev_ranks, limit=3)
    assert ranked_overall[0]["symbol"] == "CCC"
    assert ranked_overall[0]["rank_change"] == "up"
