"""
market_intelligence package

Comprehensive market intelligence and financial news engine for InvestWise AI.
"""

from app.services.market_intelligence.cache_service import market_cache
from app.services.market_intelligence.providers.base import MarketNewsProvider
from app.services.market_intelligence.providers.factory import get_market_news_provider
from app.services.market_intelligence.news_classifier import (
    classify_category,
    classify_sector,
    extract_related_instruments,
    calculate_importance_score,
    CATEGORIES,
    SECTORS,
)
from app.services.market_intelligence.sentiment_analyzer import sentiment_analyzer
from app.services.market_intelligence.sector_analyzer import sector_analyzer
from app.services.market_intelligence.market_data_service import market_data_service
from app.services.market_intelligence.news_service import news_service
from app.services.market_intelligence.market_context_engine import market_context_engine
from app.services.market_intelligence.scheduler import market_scheduler

__all__ = [
    "market_cache",
    "MarketNewsProvider",
    "get_market_news_provider",
    "classify_category",
    "classify_sector",
    "extract_related_instruments",
    "calculate_importance_score",
    "CATEGORIES",
    "SECTORS",
    "sentiment_analyzer",
    "sector_analyzer",
    "market_data_service",
    "news_service",
    "market_context_engine",
    "market_scheduler",
]
