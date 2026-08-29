"""
stock_analyzer package

Comprehensive Indian equity performance, risk, technical, and fundamental analyzer.
"""

from app.services.stock_analyzer.stock_data_provider import (
    StockMarketDataProvider,
    CuratedIndianStockProvider,
    get_stock_data_provider,
)
from app.services.stock_analyzer.stock_performance import (
    calculate_return,
    calculate_cagr,
    calculate_volatility,
    calculate_max_drawdown,
    calculate_sharpe_ratio,
    calculate_momentum_score,
    compute_stock_returns_from_history,
)
from app.services.stock_analyzer.technical_analysis import (
    calculate_sma,
    calculate_ema,
    calculate_rsi,
    calculate_bollinger_bands,
    calculate_macd,
    get_technical_summary,
)
from app.services.stock_analyzer.fundamental_analysis import evaluate_fundamental_strength
from app.services.stock_analyzer.risk_analysis import evaluate_stock_risk
from app.services.stock_analyzer.stock_scoring import (
    calculate_stock_performance_score,
    generate_stock_ranking_explanation,
)
from app.services.stock_analyzer.sector_analysis import analyze_stock_sectors
from app.services.stock_analyzer.stock_ranking import rank_stocks_by_criterion

__all__ = [
    "StockMarketDataProvider",
    "CuratedIndianStockProvider",
    "get_stock_data_provider",
    "calculate_return",
    "calculate_cagr",
    "calculate_volatility",
    "calculate_max_drawdown",
    "calculate_sharpe_ratio",
    "calculate_momentum_score",
    "compute_stock_returns_from_history",
    "calculate_sma",
    "calculate_ema",
    "calculate_rsi",
    "calculate_bollinger_bands",
    "calculate_macd",
    "get_technical_summary",
    "evaluate_fundamental_strength",
    "evaluate_stock_risk",
    "calculate_stock_performance_score",
    "generate_stock_ranking_explanation",
    "analyze_stock_sectors",
    "rank_stocks_by_criterion",
]
