"""
mutual_fund_analyzer package

Comprehensive Indian mutual fund consistency, performance, risk, and category ranking analyzer.
"""

from app.services.mutual_fund_analyzer.mf_data_provider import (
    MutualFundDataProvider,
    CuratedIndianMutualFundProvider,
    get_mutual_fund_provider,
)
from app.services.mutual_fund_analyzer.nav_service import calculate_nav_returns
from app.services.mutual_fund_analyzer.mf_performance import (
    calculate_mf_return,
    calculate_mf_cagr,
)
from app.services.mutual_fund_analyzer.mf_risk_analysis import (
    calculate_nav_volatility,
    calculate_nav_max_drawdown,
    calculate_mf_sharpe,
)
from app.services.mutual_fund_analyzer.benchmark_service import (
    get_category_benchmark,
    CATEGORY_BENCHMARKS,
)
from app.services.mutual_fund_analyzer.mf_scoring import (
    calculate_mf_consistency_score,
    generate_mf_ranking_explanation,
)
from app.services.mutual_fund_analyzer.mf_ranking import rank_mutual_funds

__all__ = [
    "MutualFundDataProvider",
    "CuratedIndianMutualFundProvider",
    "get_mutual_fund_provider",
    "calculate_nav_returns",
    "calculate_mf_return",
    "calculate_mf_cagr",
    "calculate_nav_volatility",
    "calculate_nav_max_drawdown",
    "calculate_mf_sharpe",
    "get_category_benchmark",
    "CATEGORY_BENCHMARKS",
    "calculate_mf_consistency_score",
    "generate_mf_ranking_explanation",
    "rank_mutual_funds",
]
