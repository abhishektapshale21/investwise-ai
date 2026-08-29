"""
test_mf_performance.py

Unit tests for mutual fund returns, CAGR, volatility, consistency scoring, and rankings.
"""

import pytest
from app.services.mutual_fund_analyzer.mf_performance import (
    calculate_mf_return,
    calculate_mf_cagr,
)
from app.services.mutual_fund_analyzer.mf_risk_analysis import (
    calculate_nav_volatility,
    calculate_nav_max_drawdown,
    calculate_mf_sharpe,
)
from app.services.mutual_fund_analyzer.mf_scoring import calculate_mf_consistency_score
from app.services.mutual_fund_analyzer.mf_ranking import rank_mutual_funds


def test_calculate_mf_return():
    assert calculate_mf_return(110.0, 100.0) == 10.0
    assert calculate_mf_return(90.0, 100.0) == -10.0


def test_calculate_mf_cagr():
    assert calculate_mf_cagr(133.1, 100.0, 3) == pytest.approx(10.0, abs=0.05)


def test_calculate_mf_risk_metrics():
    nav_series = [100.0, 102.0, 101.5, 104.0, 103.0, 106.0, 105.0, 108.0]
    vol = calculate_nav_volatility(nav_series)
    mdd = calculate_nav_max_drawdown(nav_series)
    sharpe = calculate_mf_sharpe(annualized_cagr=18.0, volatility=12.0, risk_free_rate=6.5)

    assert vol > 0.0
    assert mdd > 0.0
    assert sharpe == round((18.0 - 6.5) / 12.0, 2)


def test_calculate_mf_consistency_score():
    fund = {
        "return_1y": 24.5,
        "cagr_3y": 22.0,
        "cagr_5y": 21.0,
        "sharpe_ratio": 1.75,
        "max_drawdown": 12.5,
        "expense_ratio": 0.65,
        "category": "Flexi Cap",
    }
    score_res = calculate_mf_consistency_score(fund)
    assert "consistency_score" in score_res
    assert score_res["consistency_score"] >= 75.0
    assert score_res["score_stability"] >= 80.0


def test_rank_mutual_funds_within_category():
    funds = [
        {
            "scheme_code": "101", "scheme_name": "Fund Large A", "category": "Large Cap",
            "plan_type": "Direct", "option_type": "Growth", "return_1m": 2.5, "cagr_3y": 18.0,
            "consistency_score": 82.0, "overall_performance_score": 80.0,
        },
        {
            "scheme_code": "102", "scheme_name": "Fund Large B", "category": "Large Cap",
            "plan_type": "Direct", "option_type": "Growth", "return_1m": 4.5, "cagr_3y": 16.0,
            "consistency_score": 76.0, "overall_performance_score": 75.0,
        },
        {
            "scheme_code": "103", "scheme_name": "Fund Small C", "category": "Small Cap",
            "plan_type": "Direct", "option_type": "Growth", "return_1m": 8.0, "cagr_3y": 32.0,
            "consistency_score": 88.0, "overall_performance_score": 86.0,
        },
    ]

    # Filter Large Cap only
    ranked_large = rank_mutual_funds(funds, category_filter="Large Cap", period="overall", limit=5)
    assert len(ranked_large) == 2
    assert ranked_large[0]["scheme_code"] == "101"

    # Rank by 1m return
    ranked_1m = rank_mutual_funds(funds, category_filter="Large Cap", period="1m", limit=5)
    assert ranked_1m[0]["scheme_code"] == "102"
