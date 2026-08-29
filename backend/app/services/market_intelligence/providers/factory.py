"""
factory.py

Provider factory for Market Intelligence news and data providers.
Selects and configures provider adapters dynamically based on environment settings.
"""

from app.core.config import settings
from app.services.market_intelligence.providers.base import MarketNewsProvider
from app.services.market_intelligence.providers.curated_provider import CuratedMarketNewsProvider
from app.services.market_intelligence.providers.upstox_provider import UpstoxMarketNewsProvider
from app.services.market_intelligence.providers.live_rss_provider import LiveRSSMarketNewsProvider


def get_market_news_provider() -> MarketNewsProvider:
    """
    Factory function returning the configured MarketNewsProvider instance.
    """
    provider_name = (settings.MARKET_NEWS_PROVIDER or "curated").lower()

    if provider_name == "upstox":
        return UpstoxMarketNewsProvider(api_key=settings.MARKET_NEWS_API_KEY)
    elif provider_name == "rss":
        return LiveRSSMarketNewsProvider()
    else:
        return CuratedMarketNewsProvider()
