"""
upstox_provider.py

Adapter for Upstox Market Feeds & News API.
Supports Upstox live feed integration with automatic resilient fallback.
"""

import httpx
from typing import List, Dict, Any, Optional
from app.services.market_intelligence.providers.base import MarketNewsProvider
from app.services.market_intelligence.providers.curated_provider import CuratedMarketNewsProvider


class UpstoxMarketNewsProvider(MarketNewsProvider):
    """
    Upstox news provider adapter.
    """

    def __init__(self, api_key: str = "", base_url: str = "https://api.upstox.com/v2"):
        self.api_key = api_key
        self.base_url = base_url
        self.fallback = CuratedMarketNewsProvider()

    async def get_market_news(self, limit: int = 30) -> List[Dict[str, Any]]:
        if not self.api_key:
            return await self.fallback.get_market_news(limit)

        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                headers = {"Authorization": f"Bearer {self.api_key}", "Accept": "application/json"}
                response = await client.get(f"{self.base_url}/market-quote/news", headers=headers)
                if response.status_code == 200:
                    data = response.json().get("data", [])
                    if data:
                        articles = []
                        for item in data[:limit]:
                            articles.append({
                                "id": f"upstox-{item.get('id', '')}",
                                "headline": item.get("title", ""),
                                "summary": item.get("description", item.get("title", "")),
                                "source": item.get("source", "Upstox Feeds"),
                                "url": item.get("url", ""),
                                "published_at": item.get("timestamp", ""),
                                "category": "Market",
                                "sector": item.get("sector"),
                                "related_instruments": item.get("symbols", ["Nifty 50"]),
                            })
                        return articles
        except Exception:
            pass

        return await self.fallback.get_market_news(limit)

    async def get_sector_news(self, sector: str, limit: int = 15) -> List[Dict[str, Any]]:
        return await self.fallback.get_sector_news(sector, limit)

    async def get_instrument_news(self, instrument: str, limit: int = 10) -> List[Dict[str, Any]]:
        return await self.fallback.get_instrument_news(instrument, limit)

    async def get_economic_indicators(self) -> Dict[str, Any]:
        return await self.fallback.get_economic_indicators()

    async def get_market_indices(self) -> List[Dict[str, Any]]:
        return await self.fallback.get_market_indices()
