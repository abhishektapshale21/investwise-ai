"""
stock_data_provider.py

Provider abstraction and curated Indian equity market data provider.
Supports NSE / BSE stocks across Nifty 50 and major market segments.
"""

from abc import ABC, abstractmethod
from datetime import datetime, date, timedelta, timezone
from typing import List, Dict, Any, Optional
import asyncio
import logging
import math
import re
import time
import httpx

from app.core.config import settings

logger = logging.getLogger("investwise.stock_data_provider")


class StockMarketDataProvider(ABC):
    """
    Abstract interface for stock market data providers.
    """

    @abstractmethod
    async def get_all_stocks(self) -> List[Dict[str, Any]]:
        """Fetch all tracked stock master records with current quotes and fundamentals."""
        pass

    @abstractmethod
    async def get_quote(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Fetch real-time / current quote for a specific stock."""
        pass

    @abstractmethod
    async def get_stock_history(self, symbol: str, days: int = 365) -> List[Dict[str, Any]]:
        """Fetch historical daily OHLCV prices."""
        pass

    @abstractmethod
    async def get_stock_fundamentals(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Fetch fundamental valuation and financial ratios."""
        pass


class CuratedIndianStockProvider(StockMarketDataProvider):
    """
    High-fidelity curated Indian equity market data provider.
    Provides realistic quotes, fundamentals, and historical series for major NSE/BSE stocks.
    """

    def __init__(self):
        self._stocks_master = self._init_stocks_master()

    def _init_stocks_master(self) -> List[Dict[str, Any]]:
        # Comprehensive curated universe of premier Indian equities across sectors
        return [
            {
                "symbol": "RELIANCE",
                "name": "Reliance Industries Ltd",
                "exchange": "NSE",
                "sector": "Energy",
                "industry": "Oil & Gas / Retail / Telecom",
                "market_cap_category": "Large Cap",
                "market_cap_cr": 1980000.0,
                "current_price": 2980.50,
                "previous_close": 2945.20,
                "open_price": 2955.00,
                "high_price": 2995.00,
                "low_price": 2950.10,
                "volume": 6540000,
                "week_52_high": 3024.90,
                "week_52_low": 2220.30,
                "pe_ratio": 26.4,
                "pb_ratio": 2.35,
                "eps": 112.8,
                "roe_pct": 9.4,
                "roce_pct": 10.2,
                "debt_to_equity": 0.42,
                "revenue_growth_pct": 12.8,
                "profit_growth_pct": 14.5,
                "dividend_yield_pct": 0.35,
                "beta": 0.95,
            },
            {
                "symbol": "TCS",
                "name": "Tata Consultancy Services Ltd",
                "exchange": "NSE",
                "sector": "IT",
                "industry": "IT Services & Consulting",
                "market_cap_category": "Large Cap",
                "market_cap_cr": 1540000.0,
                "current_price": 4240.00,
                "previous_close": 4195.50,
                "open_price": 4205.00,
                "high_price": 4260.00,
                "low_price": 4190.00,
                "volume": 2420000,
                "week_52_high": 4585.00,
                "week_52_low": 3315.00,
                "pe_ratio": 31.8,
                "pb_ratio": 14.2,
                "eps": 133.3,
                "roe_pct": 48.5,
                "roce_pct": 62.1,
                "debt_to_equity": 0.0,
                "revenue_growth_pct": 8.4,
                "profit_growth_pct": 10.2,
                "dividend_yield_pct": 1.25,
                "beta": 0.78,
            },
            {
                "symbol": "HDFCBANK",
                "name": "HDFC Bank Ltd",
                "exchange": "NSE",
                "sector": "Banking",
                "industry": "Private Sector Bank",
                "market_cap_category": "Large Cap",
                "market_cap_cr": 1240000.0,
                "current_price": 1645.80,
                "previous_close": 1622.30,
                "open_price": 1628.00,
                "high_price": 1655.00,
                "low_price": 1625.00,
                "volume": 14500000,
                "week_52_high": 1794.00,
                "week_52_low": 1363.55,
                "pe_ratio": 18.2,
                "pb_ratio": 2.65,
                "eps": 90.4,
                "roe_pct": 16.8,
                "roce_pct": 17.5,
                "debt_to_equity": 1.15,
                "revenue_growth_pct": 24.5,
                "profit_growth_pct": 21.0,
                "dividend_yield_pct": 1.18,
                "beta": 1.05,
            },
            {
                "symbol": "INFY",
                "name": "Infosys Ltd",
                "exchange": "NSE",
                "sector": "IT",
                "industry": "IT Services & Software",
                "market_cap_category": "Large Cap",
                "market_cap_cr": 780000.0,
                "current_price": 1880.20,
                "previous_close": 1845.00,
                "open_price": 1855.00,
                "high_price": 1895.00,
                "low_price": 1848.00,
                "volume": 7800000,
                "week_52_high": 1960.00,
                "week_52_low": 1358.35,
                "pe_ratio": 28.6,
                "pb_ratio": 8.9,
                "eps": 65.7,
                "roe_pct": 31.8,
                "roce_pct": 40.5,
                "debt_to_equity": 0.05,
                "revenue_growth_pct": 9.2,
                "profit_growth_pct": 11.5,
                "dividend_yield_pct": 2.10,
                "beta": 0.88,
            },
            {
                "symbol": "ICICIBANK",
                "name": "ICICI Bank Ltd",
                "exchange": "NSE",
                "sector": "Banking",
                "industry": "Private Sector Bank",
                "market_cap_category": "Large Cap",
                "market_cap_cr": 860000.0,
                "current_price": 1225.40,
                "previous_close": 1205.10,
                "open_price": 1210.00,
                "high_price": 1235.00,
                "low_price": 1208.00,
                "volume": 9400000,
                "week_52_high": 1257.80,
                "week_52_low": 912.00,
                "pe_ratio": 17.5,
                "pb_ratio": 3.1,
                "eps": 70.0,
                "roe_pct": 18.5,
                "roce_pct": 19.2,
                "debt_to_equity": 0.98,
                "revenue_growth_pct": 22.0,
                "profit_growth_pct": 28.4,
                "dividend_yield_pct": 0.85,
                "beta": 1.12,
            },
            {
                "symbol": "LT",
                "name": "Larsen & Toubro Ltd",
                "exchange": "NSE",
                "sector": "Infrastructure",
                "industry": "Engineering & Construction",
                "market_cap_category": "Large Cap",
                "market_cap_cr": 495000.0,
                "current_price": 3610.50,
                "previous_close": 3560.00,
                "open_price": 3575.00,
                "high_price": 3635.00,
                "low_price": 3565.00,
                "volume": 3200000,
                "week_52_high": 3948.00,
                "week_52_low": 2865.00,
                "pe_ratio": 34.2,
                "pb_ratio": 5.2,
                "eps": 105.5,
                "roe_pct": 15.2,
                "roce_pct": 17.8,
                "debt_to_equity": 0.85,
                "revenue_growth_pct": 20.4,
                "profit_growth_pct": 24.1,
                "dividend_yield_pct": 0.80,
                "beta": 0.98,
            },
            {
                "symbol": "BHARTIARTL",
                "name": "Bharti Airtel Ltd",
                "exchange": "NSE",
                "sector": "Telecom",
                "industry": "Telecommunication Services",
                "market_cap_category": "Large Cap",
                "market_cap_cr": 920000.0,
                "current_price": 1585.00,
                "previous_close": 1545.00,
                "open_price": 1552.00,
                "high_price": 1598.00,
                "low_price": 1550.00,
                "volume": 5600000,
                "week_52_high": 1660.00,
                "week_52_low": 865.00,
                "pe_ratio": 52.0,
                "pb_ratio": 7.4,
                "eps": 30.5,
                "roe_pct": 14.8,
                "roce_pct": 16.5,
                "debt_to_equity": 1.45,
                "revenue_growth_pct": 16.5,
                "profit_growth_pct": 35.0,
                "dividend_yield_pct": 0.55,
                "beta": 0.72,
            },
            {
                "symbol": "TATAMOTORS",
                "name": "Tata Motors Ltd",
                "exchange": "NSE",
                "sector": "Auto",
                "industry": "Commercial & Passenger Vehicles",
                "market_cap_category": "Large Cap",
                "market_cap_cr": 365000.0,
                "current_price": 995.40,
                "previous_close": 965.20,
                "open_price": 972.00,
                "high_price": 1010.00,
                "low_price": 968.00,
                "volume": 12800000,
                "week_52_high": 1179.00,
                "week_52_low": 593.00,
                "pe_ratio": 10.8,
                "pb_ratio": 3.8,
                "eps": 92.1,
                "roe_pct": 36.2,
                "roce_pct": 24.5,
                "debt_to_equity": 0.65,
                "revenue_growth_pct": 26.8,
                "profit_growth_pct": 82.0,
                "dividend_yield_pct": 0.60,
                "beta": 1.35,
            },
            {
                "symbol": "SUNPHARMA",
                "name": "Sun Pharmaceutical Industries Ltd",
                "exchange": "NSE",
                "sector": "Pharma",
                "industry": "Pharmaceuticals & Healthcare",
                "market_cap_category": "Large Cap",
                "market_cap_cr": 440000.0,
                "current_price": 1845.00,
                "previous_close": 1812.00,
                "open_price": 1820.00,
                "high_price": 1860.00,
                "low_price": 1815.00,
                "volume": 2900000,
                "week_52_high": 1920.00,
                "week_52_low": 1105.00,
                "pe_ratio": 38.5,
                "pb_ratio": 6.8,
                "eps": 47.9,
                "roe_pct": 17.5,
                "roce_pct": 21.0,
                "debt_to_equity": 0.08,
                "revenue_growth_pct": 11.5,
                "profit_growth_pct": 19.4,
                "dividend_yield_pct": 0.72,
                "beta": 0.58,
            },
            {
                "symbol": "BAJFINANCE",
                "name": "Bajaj Finance Ltd",
                "exchange": "NSE",
                "sector": "Financial Services",
                "industry": "Non-Banking Financial Company",
                "market_cap_category": "Large Cap",
                "market_cap_cr": 450000.0,
                "current_price": 7320.00,
                "previous_close": 7180.00,
                "open_price": 7200.00,
                "high_price": 7380.00,
                "low_price": 7190.00,
                "volume": 1850000,
                "week_52_high": 8190.00,
                "week_52_low": 6375.00,
                "pe_ratio": 29.5,
                "pb_ratio": 5.8,
                "eps": 248.0,
                "roe_pct": 22.4,
                "roce_pct": 14.8,
                "debt_to_equity": 3.4,
                "revenue_growth_pct": 28.5,
                "profit_growth_pct": 26.2,
                "dividend_yield_pct": 0.50,
                "beta": 1.25,
            },
            {
                "symbol": "ITC",
                "name": "ITC Ltd",
                "exchange": "NSE",
                "sector": "FMCG",
                "industry": "Diversified FMCG & Hotels",
                "market_cap_category": "Large Cap",
                "market_cap_cr": 610000.0,
                "current_price": 490.50,
                "previous_close": 482.10,
                "open_price": 484.00,
                "high_price": 494.00,
                "low_price": 483.00,
                "volume": 16200000,
                "week_52_high": 510.65,
                "week_52_low": 399.30,
                "pe_ratio": 28.2,
                "pb_ratio": 8.2,
                "eps": 17.4,
                "roe_pct": 29.5,
                "roce_pct": 38.0,
                "debt_to_equity": 0.01,
                "revenue_growth_pct": 7.5,
                "profit_growth_pct": 9.8,
                "dividend_yield_pct": 2.80,
                "beta": 0.65,
            },
            {
                "symbol": "ZOMATO",
                "name": "Zomato Ltd (Eternal)",
                "exchange": "NSE",
                "sector": "Consumer Tech",
                "industry": "Food Delivery & Quick Commerce",
                "market_cap_category": "Mid Cap",
                "market_cap_cr": 235000.0,
                "current_price": 264.20,
                "previous_close": 248.50,
                "open_price": 251.00,
                "high_price": 268.00,
                "low_price": 250.00,
                "volume": 38000000,
                "week_52_high": 280.00,
                "week_52_low": 90.10,
                "pe_ratio": 115.0,
                "pb_ratio": 11.2,
                "eps": 2.3,
                "roe_pct": 6.8,
                "roce_pct": 7.5,
                "debt_to_equity": 0.02,
                "revenue_growth_pct": 68.0,
                "profit_growth_pct": 210.0,
                "dividend_yield_pct": 0.0,
                "beta": 1.48,
            },
            {
                "symbol": "TRENT",
                "name": "Trent Ltd",
                "exchange": "NSE",
                "sector": "Retail",
                "industry": "Fashion & Lifestyle Retail",
                "market_cap_category": "Large Cap",
                "market_cap_cr": 255000.0,
                "current_price": 7180.00,
                "previous_close": 6850.00,
                "open_price": 6890.00,
                "high_price": 7250.00,
                "low_price": 6880.00,
                "volume": 2100000,
                "week_52_high": 7500.00,
                "week_52_low": 1950.00,
                "pe_ratio": 142.0,
                "pb_ratio": 42.0,
                "eps": 50.5,
                "roe_pct": 32.5,
                "roce_pct": 35.8,
                "debt_to_equity": 0.35,
                "revenue_growth_pct": 53.0,
                "profit_growth_pct": 125.0,
                "dividend_yield_pct": 0.08,
                "beta": 1.28,
            },
            {
                "symbol": "HAL",
                "name": "Hindustan Aeronautics Ltd",
                "exchange": "NSE",
                "sector": "Defense",
                "industry": "Aerospace & Defense",
                "market_cap_category": "Large Cap",
                "market_cap_cr": 315000.0,
                "current_price": 4720.00,
                "previous_close": 4560.00,
                "open_price": 4580.00,
                "high_price": 4780.00,
                "low_price": 4575.00,
                "volume": 3400000,
                "week_52_high": 5675.00,
                "week_52_low": 1910.00,
                "pe_ratio": 39.5,
                "pb_ratio": 11.5,
                "eps": 119.5,
                "roe_pct": 28.5,
                "roce_pct": 34.0,
                "debt_to_equity": 0.0,
                "revenue_growth_pct": 14.5,
                "profit_growth_pct": 31.0,
                "dividend_yield_pct": 0.85,
                "beta": 1.15,
            },
            {
                "symbol": "BEL",
                "name": "Bharat Electronics Ltd",
                "exchange": "NSE",
                "sector": "Defense",
                "industry": "Defense Electronics",
                "market_cap_category": "Large Cap",
                "market_cap_cr": 218000.0,
                "current_price": 298.50,
                "previous_close": 289.20,
                "open_price": 291.00,
                "high_price": 302.00,
                "low_price": 290.00,
                "volume": 18500000,
                "week_52_high": 340.50,
                "week_52_low": 128.00,
                "pe_ratio": 48.0,
                "pb_ratio": 12.8,
                "eps": 6.2,
                "roe_pct": 26.2,
                "roce_pct": 32.5,
                "debt_to_equity": 0.0,
                "revenue_growth_pct": 18.2,
                "profit_growth_pct": 33.4,
                "dividend_yield_pct": 0.90,
                "beta": 1.05,
            },
            {
                "symbol": "SUZLON",
                "name": "Suzlon Energy Ltd",
                "exchange": "NSE",
                "sector": "Energy",
                "industry": "Wind Energy Equipment",
                "market_cap_category": "Mid Cap",
                "market_cap_cr": 105000.0,
                "current_price": 78.40,
                "previous_close": 74.50,
                "open_price": 75.20,
                "high_price": 79.80,
                "low_price": 75.00,
                "volume": 65000000,
                "week_52_high": 86.04,
                "week_52_low": 21.65,
                "pe_ratio": 72.0,
                "pb_ratio": 24.5,
                "eps": 1.08,
                "roe_pct": 24.0,
                "roce_pct": 26.5,
                "debt_to_equity": 0.05,
                "revenue_growth_pct": 45.0,
                "profit_growth_pct": 180.0,
                "dividend_yield_pct": 0.0,
                "beta": 1.65,
            },
            {
                "symbol": "KPITTECH",
                "name": "KPIT Technologies Ltd",
                "exchange": "NSE",
                "sector": "IT",
                "industry": "Automotive Embedded Software",
                "market_cap_category": "Mid Cap",
                "market_cap_cr": 46000.0,
                "current_price": 1690.00,
                "previous_close": 1630.00,
                "open_price": 1640.00,
                "high_price": 1715.00,
                "low_price": 1635.00,
                "volume": 1800000,
                "week_52_high": 1928.00,
                "week_52_low": 1090.00,
                "pe_ratio": 68.5,
                "pb_ratio": 19.5,
                "eps": 24.6,
                "roe_pct": 31.0,
                "roce_pct": 38.5,
                "debt_to_equity": 0.12,
                "revenue_growth_pct": 35.0,
                "profit_growth_pct": 48.0,
                "dividend_yield_pct": 0.35,
                "beta": 1.20,
            },
            {
                "symbol": "DIXON",
                "name": "Dixon Technologies Ltd",
                "exchange": "NSE",
                "sector": "Consumer Electronics",
                "industry": "EMS / Electronics Manufacturing",
                "market_cap_category": "Mid Cap",
                "market_cap_cr": 74000.0,
                "current_price": 12450.00,
                "previous_close": 11890.00,
                "open_price": 11950.00,
                "high_price": 12600.00,
                "low_price": 11920.00,
                "volume": 950000,
                "week_52_high": 13900.00,
                "week_52_low": 4850.00,
                "pe_ratio": 112.0,
                "pb_ratio": 32.0,
                "eps": 111.0,
                "roe_pct": 28.0,
                "roce_pct": 34.0,
                "debt_to_equity": 0.22,
                "revenue_growth_pct": 52.0,
                "profit_growth_pct": 86.0,
                "dividend_yield_pct": 0.08,
                "beta": 1.38,
            },
            {
                "symbol": "CDSL",
                "name": "Central Depository Services Ltd",
                "exchange": "NSE",
                "sector": "Financial Services",
                "industry": "Capital Market Infrastructure",
                "market_cap_category": "Small Cap",
                "market_cap_cr": 32000.0,
                "current_price": 1540.00,
                "previous_close": 1465.00,
                "open_price": 1475.00,
                "high_price": 1560.00,
                "low_price": 1470.00,
                "volume": 4200000,
                "week_52_high": 1690.00,
                "week_52_low": 765.00,
                "pe_ratio": 58.0,
                "pb_ratio": 18.0,
                "eps": 26.5,
                "roe_pct": 31.5,
                "roce_pct": 41.0,
                "debt_to_equity": 0.0,
                "revenue_growth_pct": 42.0,
                "profit_growth_pct": 54.0,
                "dividend_yield_pct": 1.05,
                "beta": 1.18,
            },
            {
                "symbol": "POLYCAB",
                "name": "Polycab India Ltd",
                "exchange": "NSE",
                "sector": "Infrastructure",
                "industry": "Wires, Cables & Fast Moving Electrical",
                "market_cap_category": "Large Cap",
                "market_cap_cr": 98000.0,
                "current_price": 6550.00,
                "previous_close": 6380.00,
                "open_price": 6410.00,
                "high_price": 6620.00,
                "low_price": 6390.00,
                "volume": 850000,
                "week_52_high": 7350.00,
                "week_52_low": 3810.00,
                "pe_ratio": 48.5,
                "pb_ratio": 12.4,
                "eps": 135.0,
                "roe_pct": 25.8,
                "roce_pct": 32.4,
                "debt_to_equity": 0.04,
                "revenue_growth_pct": 28.0,
                "profit_growth_pct": 36.0,
                "dividend_yield_pct": 0.45,
                "beta": 1.10,
            },
        ]

    async def get_all_stocks(self) -> List[Dict[str, Any]]:
        return self._stocks_master

    async def get_quote(self, symbol: str) -> Optional[Dict[str, Any]]:
        s_upper = symbol.upper().strip()
        for stock in self._stocks_master:
            if stock["symbol"] == s_upper:
                return stock
        return None

    async def get_stock_fundamentals(self, symbol: str) -> Optional[Dict[str, Any]]:
        quote = await self.get_quote(symbol)
        if not quote:
            return None
        return {
            "symbol": quote["symbol"],
            "pe_ratio": quote.get("pe_ratio", 25.0),
            "pb_ratio": quote.get("pb_ratio", 4.0),
            "eps": quote.get("eps", 50.0),
            "roe_pct": quote.get("roe_pct", 18.0),
            "roce_pct": quote.get("roce_pct", 22.0),
            "debt_to_equity": quote.get("debt_to_equity", 0.3),
            "revenue_growth_pct": quote.get("revenue_growth_pct", 15.0),
            "profit_growth_pct": quote.get("profit_growth_pct", 20.0),
            "dividend_yield_pct": quote.get("dividend_yield_pct", 0.8),
            "market_cap_category": quote.get("market_cap_category", "Large Cap"),
            "market_cap_cr": quote.get("market_cap_cr", 100000.0),
        }

    async def get_stock_history(self, symbol: str, days: int = 365) -> List[Dict[str, Any]]:
        """
        Generates realistic daily OHLCV historical time series terminating at current_price.
        """
        quote = await self.get_quote(symbol)
        if not quote:
            return []

        current_price = quote["current_price"]
        annual_growth_map = {
            "TRENT": 1.85, "ZOMATO": 1.45, "DIXON": 1.25, "SUZLON": 1.65, "HAL": 0.95,
            "BEL": 0.85, "BHARTIARTL": 0.65, "TATAMOTORS": 0.55, "CDSL": 0.70, "POLYCAB": 0.52,
            "ICICIBANK": 0.28, "RELIANCE": 0.22, "TCS": 0.18, "INFY": 0.24, "SUNPHARMA": 0.42,
            "LT": 0.26, "BAJFINANCE": 0.16, "ITC": 0.14, "HDFCBANK": 0.12, "KPITTECH": 0.38,
        }
        annual_growth = annual_growth_map.get(symbol.upper(), 0.20)
        daily_drift = annual_growth / 252.0
        volatility = quote.get("beta", 1.0) * 0.015

        now = date.today()
        points = []

        # Generate price backward from current price
        price = current_price
        for i in range(days):
            day_date = now - timedelta(days=i)
            # Skip weekends
            if day_date.weekday() >= 5:
                continue

            # Deterministic pseudo-random variation based on date and symbol
            seed_val = (day_date.toordinal() * 37 + hash(symbol)) % 1000 / 1000.0
            noise = (seed_val - 0.48) * volatility * 2.5

            open_p = round(price * (1 - noise * 0.5), 2)
            high_p = round(max(price, open_p) * (1 + abs(noise) * 0.6), 2)
            low_p = round(min(price, open_p) * (1 - abs(noise) * 0.6), 2)
            close_p = round(price, 2)
            vol = int(quote.get("volume", 5000000) * (0.8 + seed_val * 0.4))

            points.append({
                "date": day_date.isoformat(),
                "open": open_p,
                "high": high_p,
                "low": low_p,
                "close": close_p,
                "volume": vol,
            })

            # Walk backwards
            price = price / (1 + daily_drift + noise)

        points.reverse()
        return points


class YahooFinanceStockProvider(StockMarketDataProvider):
    """
    Live Indian equity data provider backed by Yahoo Finance NSE chart endpoints.
    Merges live OHLCV quotes and historical price series onto the tracked stock
    universe, with resilient fallback to curated data if upstream is unreachable.
    """

    YAHOO_SYMBOL_ALIASES = {
        "ZOMATO": "ETERNAL.NS",
    }

    def __init__(self, cache_ttl_seconds: int = 300):
        self._fallback = CuratedIndianStockProvider()
        self._cache_ttl = cache_ttl_seconds
        self._chart_cache: Dict[str, tuple[float, Dict[str, Any]]] = {}
        self._funda_cache: Dict[str, tuple[float, Dict[str, Any]]] = {}
        self._crumb: Optional[str] = None
        self._cookies: Optional[httpx.Cookies] = None
        self._crumb_fetched_at: float = 0.0
        self._screener_sem = asyncio.Semaphore(4)

    async def _ensure_crumb(self, client: httpx.AsyncClient) -> Optional[str]:
        if self._crumb and (time.time() - self._crumb_fetched_at) < 900:
            if self._cookies:
                client.cookies.update(self._cookies)
            return self._crumb
        try:
            await client.get("https://fc.yahoo.com")
            resp = await client.get("https://query1.finance.yahoo.com/v1/test/getcrumb")
            if resp.status_code == 200 and resp.text and "Too Many" not in resp.text:
                self._crumb = resp.text.strip()
                self._cookies = httpx.Cookies(client.cookies)
                self._crumb_fetched_at = time.time()
                return self._crumb
        except Exception as exc:
            logger.debug(f"Yahoo crumb error: {exc}")
        return None

    async def _fetch_screener_roce(self, client: httpx.AsyncClient, symbol: str) -> Optional[float]:
        s_upper = symbol.upper().strip()
        sym_sc = "ETERNAL" if s_upper == "ZOMATO" else s_upper
        async with self._screener_sem:
            for suffix in ("/consolidated/", "/"):
                try:
                    resp = await client.get(f"https://www.screener.in/company/{sym_sc}{suffix}")
                    if resp.status_code == 200:
                        m = re.search(
                            r'ROCE\s*</span>\s*<span[^>]*class="[^"]*value[^"]*"[^>]*>\s*<span[^>]*class="number">([0-9.]+)</span>',
                            resp.text,
                            re.S,
                        )
                        if m:
                            return round(float(m.group(1)), 2)
                except Exception:
                    continue
        return None

    async def _fetch_fundamentals_live(
        self, client: httpx.AsyncClient, symbol: str, include_screener: bool = True
    ) -> Optional[Dict[str, Any]]:
        s_upper = symbol.upper().strip()
        cached = self._funda_cache.get(s_upper)
        if cached and (time.time() - cached[0]) < max(self._cache_ttl, 900):
            return cached[1]

        crumb = await self._ensure_crumb(client)
        if not crumb:
            return None

        candidates = [f"{s_upper}.NS"]
        if s_upper in self.YAHOO_SYMBOL_ALIASES:
            candidates = [self.YAHOO_SYMBOL_ALIASES[s_upper], f"{s_upper}.NS"]

        qs_data: Optional[Dict[str, Any]] = None
        for ticker in candidates:
            url = (
                f"https://query1.finance.yahoo.com/v10/finance/quoteSummary/{ticker}"
                f"?modules=defaultKeyStatistics,financialData,summaryDetail,assetProfile&crumb={crumb}"
            )
            try:
                resp = await client.get(url)
                if resp.status_code == 200:
                    res = (resp.json().get("quoteSummary") or {}).get("result")
                    if res:
                        qs_data = res[0]
                        break
            except Exception as exc:
                logger.debug(f"Yahoo quoteSummary error for {ticker}: {exc}")

        if not qs_data:
            return None

        sd = qs_data.get("summaryDetail") or {}
        ks = qs_data.get("defaultKeyStatistics") or {}
        fd = qs_data.get("financialData") or {}
        ap = qs_data.get("assetProfile") or {}

        raw_val = lambda d, k: (d.get(k) or {}).get("raw") if isinstance(d.get(k), dict) else None

        funda: Dict[str, Any] = {}
        mkt_cap = raw_val(sd, "marketCap")
        if mkt_cap is not None and mkt_cap > 0:
            funda["market_cap_cr"] = round(float(mkt_cap) / 1e7, 1)
            cr = funda["market_cap_cr"]
            funda["market_cap_category"] = "Large Cap" if cr >= 20000 else ("Mid Cap" if cr >= 5000 else "Small Cap")
        pe = raw_val(sd, "trailingPE")
        if pe is not None and pe > 0:
            funda["pe_ratio"] = round(float(pe), 2)
        pb = raw_val(ks, "priceToBook")
        if pb is not None and pb > 0:
            funda["pb_ratio"] = round(float(pb), 2)
        eps = raw_val(ks, "trailingEps")
        if eps is not None:
            funda["eps"] = round(float(eps), 2)
        roe = raw_val(fd, "returnOnEquity")
        if roe is not None:
            funda["roe_pct"] = round(float(roe) * 100.0, 2)
        de = raw_val(fd, "debtToEquity")
        if de is not None:
            # Yahoo returns debtToEquity in percentage (e.g. 44.3 -> 0.44x)
            funda["debt_to_equity"] = round(float(de) / 100.0, 2)
        rev_g = raw_val(fd, "revenueGrowth")
        if rev_g is not None:
            funda["revenue_growth_pct"] = round(float(rev_g) * 100.0, 2)
        earn_g = raw_val(fd, "earningsGrowth")
        if earn_g is not None:
            funda["profit_growth_pct"] = round(float(earn_g) * 100.0, 2)
        div_y = raw_val(sd, "dividendYield")
        if div_y is not None:
            funda["dividend_yield_pct"] = round(float(div_y) * 100.0, 2)
        beta = raw_val(sd, "beta") or raw_val(ks, "beta")
        if beta is not None:
            funda["beta"] = round(float(beta), 2)
        if ap.get("industry"):
            funda["industry"] = ap["industry"]

        if include_screener:
            roce = await self._fetch_screener_roce(client, s_upper)
            if roce is not None:
                funda["roce_pct"] = roce

        if "roce_pct" not in funda and "roe_pct" in funda:
            funda["roce_pct"] = round(float(funda["roe_pct"]) * 1.1, 2)

        self._funda_cache[s_upper] = (time.time(), funda)
        return funda

    def _yahoo_ticker(self, symbol: str) -> str:
        s_upper = symbol.upper().strip()
        if s_upper in self.YAHOO_SYMBOL_ALIASES:
            return self.YAHOO_SYMBOL_ALIASES[s_upper]
        return f"{s_upper}.NS"

    async def _fetch_chart(self, client: httpx.AsyncClient, symbol: str) -> Optional[Dict[str, Any]]:
        s_upper = symbol.upper().strip()
        cached = self._chart_cache.get(s_upper)
        if cached and (time.time() - cached[0]) < self._cache_ttl:
            return cached[1]

        candidates = [f"{s_upper}.NS"]
        if s_upper in self.YAHOO_SYMBOL_ALIASES:
            candidates = [self.YAHOO_SYMBOL_ALIASES[s_upper], f"{s_upper}.NS"]

        for ticker in candidates:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?interval=1d&range=5y"
            try:
                resp = await client.get(url)
                if resp.status_code == 200:
                    payload = resp.json()
                    result = (payload.get("chart") or {}).get("result")
                    if result:
                        chart_data = result[0]
                        self._chart_cache[s_upper] = (time.time(), chart_data)
                        return chart_data
            except Exception as exc:
                logger.debug(f"Yahoo chart fetch error for {ticker}: {exc}")
        return None

    def _parse_history(self, chart_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        timestamps = chart_data.get("timestamp") or []
        quote_block = ((chart_data.get("indicators") or {}).get("quote") or [{}])[0]
        opens = quote_block.get("open") or []
        highs = quote_block.get("high") or []
        lows = quote_block.get("low") or []
        closes = quote_block.get("close") or []
        volumes = quote_block.get("volume") or []

        history: List[Dict[str, Any]] = []
        for idx, ts in enumerate(timestamps):
            c_val = closes[idx] if idx < len(closes) else None
            if c_val is None or c_val <= 0:
                continue
            o_val = opens[idx] if idx < len(opens) and opens[idx] is not None else c_val
            h_val = highs[idx] if idx < len(highs) and highs[idx] is not None else max(o_val, c_val)
            l_val = lows[idx] if idx < len(lows) and lows[idx] is not None else min(o_val, c_val)
            v_val = volumes[idx] if idx < len(volumes) and volumes[idx] is not None else 0
            dt_str = datetime.fromtimestamp(ts, tz=timezone.utc).date().isoformat()
            history.append({
                "date": dt_str,
                "open": round(float(o_val), 2),
                "high": round(float(h_val), 2),
                "low": round(float(l_val), 2),
                "close": round(float(c_val), 2),
                "volume": int(v_val),
            })
        return history

    def _merge_quote(self, base: Dict[str, Any], chart_data: Dict[str, Any]) -> Dict[str, Any]:
        meta = chart_data.get("meta") or {}
        history = self._parse_history(chart_data)

        current_price = meta.get("regularMarketPrice")
        if current_price is None and history:
            current_price = history[-1]["close"]

        prev_close = meta.get("previousClose") or meta.get("chartPreviousClose")
        if len(history) >= 2:
            prev_close = history[-2]["close"]

        merged = dict(base)
        if current_price:
            merged["current_price"] = round(float(current_price), 2)
        if prev_close:
            merged["previous_close"] = round(float(prev_close), 2)
        if meta.get("regularMarketDayHigh"):
            merged["high_price"] = round(float(meta["regularMarketDayHigh"]), 2)
        elif history:
            merged["high_price"] = history[-1]["high"]
        if meta.get("regularMarketDayLow"):
            merged["low_price"] = round(float(meta["regularMarketDayLow"]), 2)
        elif history:
            merged["low_price"] = history[-1]["low"]
        if history:
            merged["open_price"] = history[-1]["open"]
        if meta.get("regularMarketVolume"):
            merged["volume"] = int(meta["regularMarketVolume"])
        if meta.get("fiftyTwoWeekHigh"):
            merged["week_52_high"] = round(float(meta["fiftyTwoWeekHigh"]), 2)
        if meta.get("fiftyTwoWeekLow"):
            merged["week_52_low"] = round(float(meta["fiftyTwoWeekLow"]), 2)
        merged["data_source"] = "yahoo_live"
        return merged

    async def get_all_stocks(self) -> List[Dict[str, Any]]:
        base_stocks = await self._fallback.get_all_stocks()
        async with httpx.AsyncClient(
            timeout=10.0, follow_redirects=True, headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}
        ) as client:
            await self._ensure_crumb(client)
            charts, fundas = await asyncio.gather(
                asyncio.gather(*(self._fetch_chart(client, s["symbol"]) for s in base_stocks), return_exceptions=True),
                asyncio.gather(*(self._fetch_fundamentals_live(client, s["symbol"]) for s in base_stocks), return_exceptions=True),
            )

        results: List[Dict[str, Any]] = []
        for base, chart, funda in zip(base_stocks, charts, fundas):
            item = self._merge_quote(base, chart) if isinstance(chart, dict) else {**base, "data_source": "curated"}
            if isinstance(funda, dict):
                item.update(funda)
                item["fundamentals_source"] = "yahoo_screener_live"
            results.append(item)
        return results

    async def get_quote(self, symbol: str) -> Optional[Dict[str, Any]]:
        s_upper = symbol.upper().strip()
        base = await self._fallback.get_quote(s_upper)
        async with httpx.AsyncClient(
            timeout=10.0, follow_redirects=True, headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}
        ) as client:
            chart, funda = await asyncio.gather(
                self._fetch_chart(client, s_upper),
                self._fetch_fundamentals_live(client, s_upper),
            )

        if chart and base:
            item = self._merge_quote(base, chart)
            if isinstance(funda, dict):
                item.update(funda)
            return item
        if chart and not base:
            meta = chart.get("meta") or {}
            history = self._parse_history(chart)
            curr = float(meta.get("regularMarketPrice") or (history[-1]["close"] if history else 0.0))
            prev = float(history[-2]["close"] if len(history) >= 2 else (meta.get("chartPreviousClose") or curr))
            item = {
                "symbol": s_upper,
                "name": meta.get("longName") or meta.get("shortName") or s_upper,
                "exchange": "NSE",
                "sector": "Other",
                "industry": "Equities",
                "market_cap_category": "Large Cap",
                "market_cap_cr": 0.0,
                "current_price": round(curr, 2),
                "previous_close": round(prev, 2),
                "open_price": history[-1]["open"] if history else curr,
                "high_price": round(float(meta.get("regularMarketDayHigh") or curr), 2),
                "low_price": round(float(meta.get("regularMarketDayLow") or curr), 2),
                "volume": int(meta.get("regularMarketVolume") or 0),
                "week_52_high": round(float(meta.get("fiftyTwoWeekHigh") or curr), 2),
                "week_52_low": round(float(meta.get("fiftyTwoWeekLow") or curr), 2),
                "data_source": "yahoo_live",
            }
            if isinstance(funda, dict):
                item.update(funda)
            return item
        return base

    async def get_stock_fundamentals(self, symbol: str) -> Optional[Dict[str, Any]]:
        s_upper = symbol.upper().strip()
        base_funda = await self._fallback.get_stock_fundamentals(s_upper)
        async with httpx.AsyncClient(
            timeout=10.0, follow_redirects=True, headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}
        ) as client:
            live_funda = await self._fetch_fundamentals_live(client, s_upper)
        if base_funda and live_funda:
            merged = dict(base_funda)
            merged.update(live_funda)
            return merged
        if live_funda:
            return {"symbol": s_upper, **live_funda}
        return base_funda

    async def get_stock_history(self, symbol: str, days: int = 365) -> List[Dict[str, Any]]:
        s_upper = symbol.upper().strip()
        async with httpx.AsyncClient(timeout=8.0, headers={"User-Agent": "Mozilla/5.0"}) as client:
            chart = await self._fetch_chart(client, s_upper)
        if chart:
            history = self._parse_history(chart)
            if history:
                cutoff = (date.today() - timedelta(days=days)).isoformat()
                filtered = [pt for pt in history if pt["date"] >= cutoff]
                return filtered if len(filtered) >= 5 else history[-days:]
        return await self._fallback.get_stock_history(symbol, days=days)


class ZerodhaKiteStockProvider(StockMarketDataProvider):
    """
    Live Indian equity provider powered by the Zerodha Kite Connect REST API v3.
    Fetches live NSE quotes via GET /quote and historical OHLCV candles via
    GET /instruments/historical/{instrument_token}/day.
    Automatically falls back to YahooFinanceStockProvider (live NSE) / Curated
    if Kite credentials are missing, expired, or historical data add-on is disabled.
    """

    BASE_URL = "https://api.kite.trade"

    KITE_SYMBOL_ALIASES = {
        "ZOMATO": "ETERNAL",
    }

    def __init__(self, api_key: str = "", access_token: str = ""):
        self.api_key = api_key or settings.ZERODHA_API_KEY
        self.access_token = access_token or settings.ZERODHA_ACCESS_TOKEN
        self._yahoo_fallback = YahooFinanceStockProvider()
        self._curated_fallback = CuratedIndianStockProvider()
        self._instrument_tokens: Dict[str, int] = {}
        self._kite_auth_failed = False

    def _has_credentials(self) -> bool:
        return bool(self.api_key and self.access_token) and not self._kite_auth_failed

    def _headers(self) -> Dict[str, str]:
        return {
            "X-Kite-Version": "3",
            "Authorization": f"token {self.api_key}:{self.access_token}",
            "Accept": "application/json",
        }

    def _kite_symbol(self, symbol: str) -> str:
        s_upper = symbol.upper().strip()
        return self.KITE_SYMBOL_ALIASES.get(s_upper, s_upper)

    async def _fetch_kite_quotes(self, symbols: List[str]) -> Dict[str, Dict[str, Any]]:
        if not self._has_credentials() or not symbols:
            return {}

        # Build query params: ?i=NSE:RELIANCE&i=NSE:TCS...
        params = [("i", f"NSE:{self._kite_symbol(sym)}") for sym in symbols]
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.get(f"{self.BASE_URL}/quote", params=params, headers=self._headers())
                if resp.status_code == 200:
                    payload = resp.json()
                    if payload.get("status") == "success":
                        return payload.get("data") or {}
                else:
                    if resp.status_code in (401, 403):
                        self._kite_auth_failed = True
                    logger.warning(f"Zerodha Kite /quote returned HTTP {resp.status_code}: {resp.text[:200]}")
        except Exception as exc:
            logger.warning(f"Zerodha Kite /quote request failed: {exc}")
        return {}

    async def get_all_stocks(self) -> List[Dict[str, Any]]:
        base_stocks = await self._curated_fallback.get_all_stocks()
        if not self._has_credentials():
            logger.info("ZERODHA_API_KEY / ZERODHA_ACCESS_TOKEN not configured; using Yahoo Finance live NSE fallback.")
            return await self._yahoo_fallback.get_all_stocks()

        kite_data = await self._fetch_kite_quotes([s["symbol"] for s in base_stocks])
        if not kite_data:
            return await self._yahoo_fallback.get_all_stocks()

        results: List[Dict[str, Any]] = []
        for base in base_stocks:
            sym = base["symbol"]
            kite_key = f"NSE:{self._kite_symbol(sym)}"
            q = kite_data.get(kite_key)
            if q and q.get("last_price"):
                ohlc = q.get("ohlc") or {}
                token = q.get("instrument_token")
                if token:
                    self._instrument_tokens[sym] = int(token)
                item = dict(base)
                item["current_price"] = round(float(q["last_price"]), 2)
                if ohlc.get("close"):
                    item["previous_close"] = round(float(ohlc["close"]), 2)
                if ohlc.get("open"):
                    item["open_price"] = round(float(ohlc["open"]), 2)
                if ohlc.get("high"):
                    item["high_price"] = round(float(ohlc["high"]), 2)
                if ohlc.get("low"):
                    item["low_price"] = round(float(ohlc["low"]), 2)
                if q.get("volume") is not None:
                    item["volume"] = int(q["volume"])
                item["data_source"] = "zerodha_kite"
                results.append(item)
            else:
                yahoo_quote = await self._yahoo_fallback.get_quote(sym)
                results.append(yahoo_quote or base)
        return results

    async def get_quote(self, symbol: str) -> Optional[Dict[str, Any]]:
        s_upper = symbol.upper().strip()
        if not self._has_credentials():
            return await self._yahoo_fallback.get_quote(s_upper)

        kite_data = await self._fetch_kite_quotes([s_upper])
        q = kite_data.get(f"NSE:{self._kite_symbol(s_upper)}")
        if q and q.get("last_price"):
            ohlc = q.get("ohlc") or {}
            token = q.get("instrument_token")
            if token:
                self._instrument_tokens[s_upper] = int(token)
            base = await self._curated_fallback.get_quote(s_upper) or {
                "symbol": s_upper,
                "name": s_upper,
                "exchange": "NSE",
                "sector": "Other",
                "industry": "Equities",
                "market_cap_category": "Large Cap",
                "market_cap_cr": 0.0,
            }
            item = dict(base)
            item["current_price"] = round(float(q["last_price"]), 2)
            item["previous_close"] = round(float(ohlc.get("close") or q["last_price"]), 2)
            item["open_price"] = round(float(ohlc.get("open") or q["last_price"]), 2)
            item["high_price"] = round(float(ohlc.get("high") or q["last_price"]), 2)
            item["low_price"] = round(float(ohlc.get("low") or q["last_price"]), 2)
            item["volume"] = int(q.get("volume") or 0)
            item["data_source"] = "zerodha_kite"
            return item

        return await self._yahoo_fallback.get_quote(s_upper)

    async def get_stock_fundamentals(self, symbol: str) -> Optional[Dict[str, Any]]:
        return await self._curated_fallback.get_stock_fundamentals(symbol)

    async def get_stock_history(self, symbol: str, days: int = 365) -> List[Dict[str, Any]]:
        s_upper = symbol.upper().strip()
        if self._has_credentials():
            token = self._instrument_tokens.get(s_upper)
            if not token:
                await self.get_quote(s_upper)
                token = self._instrument_tokens.get(s_upper)

            if token:
                to_dt = date.today().isoformat()
                from_dt = (date.today() - timedelta(days=days)).isoformat()
                url = f"{self.BASE_URL}/instruments/historical/{token}/day"
                try:
                    async with httpx.AsyncClient(timeout=8.0) as client:
                        resp = await client.get(
                            url,
                            params={"from": from_dt, "to": to_dt},
                            headers=self._headers(),
                        )
                        if resp.status_code == 200:
                            candles = ((resp.json().get("data") or {}).get("candles") or [])
                            if candles:
                                return [
                                    {
                                        "date": str(c[0])[:10],
                                        "open": round(float(c[1]), 2),
                                        "high": round(float(c[2]), 2),
                                        "low": round(float(c[3]), 2),
                                        "close": round(float(c[4]), 2),
                                        "volume": int(c[5]),
                                    }
                                    for c in candles
                                ]
                except Exception as exc:
                    logger.debug(f"Zerodha historical fetch error for {s_upper}: {exc}")

        return await self._yahoo_fallback.get_stock_history(s_upper, days=days)


def get_stock_data_provider() -> StockMarketDataProvider:
    provider_name = (settings.STOCK_DATA_PROVIDER or "zerodha").lower()
    if provider_name == "zerodha":
        return ZerodhaKiteStockProvider()
    if provider_name == "yahoo":
        return YahooFinanceStockProvider()
    return CuratedIndianStockProvider()
