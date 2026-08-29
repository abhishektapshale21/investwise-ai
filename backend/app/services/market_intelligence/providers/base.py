"""
base.py

Abstract base class for Market News and Market Data providers.
Decouples data access from any specific vendor (Upstox, Yahoo Finance, Finnhub, RSS, etc.).
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class MarketNewsProvider(ABC):
    """
    Abstract interface for market news and market data providers.
    All providers must implement these methods and return standardized dictionaries.
    """

    @abstractmethod
    async def get_market_news(self, limit: int = 30) -> List[Dict[str, Any]]:
        """
        Fetch recent general market news articles across Indian and global markets.
        Each article dict must have:
          id, headline, summary, source, url, published_at, category, sector, related_instruments
        """
        pass

    @abstractmethod
    async def get_sector_news(self, sector: str, limit: int = 15) -> List[Dict[str, Any]]:
        """
        Fetch recent news filtered by sector (e.g. Banking, IT, Pharma, Auto, Energy, etc.).
        """
        pass

    @abstractmethod
    async def get_instrument_news(self, instrument: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Fetch recent news filtered by instrument (e.g. Nifty 50, Sensex, Gold, Bank Nifty).
        """
        pass

    @abstractmethod
    async def get_economic_indicators(self) -> Dict[str, Any]:
        """
        Fetch current key macroeconomic indicators:
          CPI Inflation, GDP Growth, RBI Repo Rate, US Fed Rate, 10Y Yield, etc.
        """
        pass

    @abstractmethod
    async def get_market_indices(self) -> List[Dict[str, Any]]:
        """
        Fetch current index snapshot (Nifty 50, Sensex, Bank Nifty, Nifty IT, Gold INR, USD/INR, 10Y G-Sec).
        """
        pass
