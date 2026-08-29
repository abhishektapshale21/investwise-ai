"""
live_rss_provider.py

RSS / HTTP feeds adapter for Indian & global market headlines with fallback.
"""

import httpx
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from typing import List, Dict, Any
from app.services.market_intelligence.providers.base import MarketNewsProvider
from app.services.market_intelligence.providers.curated_provider import CuratedMarketNewsProvider


class LiveRSSMarketNewsProvider(MarketNewsProvider):
    """
    Live news provider fetching from standard financial RSS endpoints.
    """

    def __init__(self, rss_urls: List[str] = None):
        self.rss_urls = rss_urls or [
            "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
            "https://www.livemint.com/rss/markets",
        ]
        self.fallback = CuratedMarketNewsProvider()

    async def get_market_news(self, limit: int = 30) -> List[Dict[str, Any]]:
        articles = []
        try:
            async with httpx.AsyncClient(timeout=4.0, follow_redirects=True) as client:
                for url in self.rss_urls:
                    try:
                        resp = await client.get(url)
                        if resp.status_code == 200:
                            root = ET.fromstring(resp.text)
                            for idx, item in enumerate(root.findall(".//item")):
                                title = item.findtext("title") or ""
                                desc = item.findtext("description") or title
                                link = item.findtext("link") or ""
                                pub_date = item.findtext("pubDate") or datetime.now(timezone.utc).isoformat()
                                if title:
                                    articles.append({
                                        "id": f"rss-{len(articles) + 1}",
                                        "headline": title.strip(),
                                        "summary": desc.strip()[:400],
                                        "source": "Financial RSS Wire",
                                        "url": link.strip(),
                                        "published_at": pub_date,
                                        "category": "Market",
                                        "sector": None,
                                        "related_instruments": ["Nifty 50"],
                                    })
                                if len(articles) >= limit:
                                    break
                    except Exception:
                        continue
        except Exception:
            pass

        if not articles:
            return await self.fallback.get_market_news(limit)
        return articles[:limit]

    async def get_sector_news(self, sector: str, limit: int = 15) -> List[Dict[str, Any]]:
        return await self.fallback.get_sector_news(sector, limit)

    async def get_instrument_news(self, instrument: str, limit: int = 10) -> List[Dict[str, Any]]:
        return await self.fallback.get_instrument_news(instrument, limit)

    async def get_economic_indicators(self) -> Dict[str, Any]:
        return await self.fallback.get_economic_indicators()

    async def get_market_indices(self) -> List[Dict[str, Any]]:
        return await self.fallback.get_market_indices()
