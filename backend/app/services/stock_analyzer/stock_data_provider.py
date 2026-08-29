"""
stock_data_provider.py

Provider abstraction and curated Indian equity market data provider.
Supports NSE / BSE stocks across Nifty 50 and major market segments.
"""

from abc import ABC, abstractmethod
from datetime import datetime, date, timedelta, timezone
from typing import List, Dict, Any, Optional
import math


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


def get_stock_data_provider() -> StockMarketDataProvider:
    return CuratedIndianStockProvider()
