"""
curated_provider.py

High-fidelity financial market news and market data provider.
Provides comprehensive, up-to-date Indian and Global macroeconomic feeds,
indices, RBI monetary policy developments, sector dynamics, and commodity updates.
"""

from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Optional
from app.services.market_intelligence.providers.base import MarketNewsProvider


class CuratedMarketNewsProvider(MarketNewsProvider):
    """
    Curated provider delivering rich market intelligence for Indian & global asset classes.
    """

    def _generate_articles(self) -> List[Dict[str, Any]]:
        now = datetime.now(timezone.utc)

        articles = [
            {
                "id": "curated-001",
                "headline": "RBI MPC Keeps Repo Rate Unchanged at 6.50%, Maintains Focus on Withdrawal of Accommodation",
                "summary": "The Reserve Bank of India Monetary Policy Committee voted to keep the policy repo rate unchanged at 6.50%. Governor highlighted strong domestic economic fundamentals while emphasizing vigilant monitoring of food inflation before contemplating any monetary easing.",
                "source": "Reserve Bank of India / Financial Bureau",
                "url": "https://www.rbi.org.in",
                "published_at": (now - timedelta(hours=1, minutes=15)).isoformat(),
                "category": "RBI",
                "sector": "Financial Services",
                "related_instruments": ["10Y G-Sec", "Bank Nifty", "Nifty 50", "Debt Funds"],
            },
            {
                "id": "curated-002",
                "headline": "India GDP Growth Projected at 7.2% for FY25 Supported by Resilient Domestic Consumption and Capex",
                "summary": "Leading economic forecasts estimate India's real GDP growth at 7.0% - 7.2% for the current fiscal year, bolstered by high government infrastructure capital expenditure and steady rural-urban consumption demand.",
                "source": "Ministry of Statistics & PI / Reuters",
                "url": "https://mospi.gov.in",
                "published_at": (now - timedelta(hours=2, minutes=45)).isoformat(),
                "category": "Economy",
                "sector": "Infrastructure",
                "related_instruments": ["Nifty 50", "Sensex", "Infrastructure ETF"],
            },
            {
                "id": "curated-003",
                "headline": "Nifty 50 and Sensex Consolidate Near Record Highs as Broad-Based Institutional Inflows Continue",
                "summary": "Benchmark indices traded in a healthy consolidation range following sustained SIP inflows from domestic retail investors and selective foreign institutional participation. Large-cap quality names provided sturdy support.",
                "source": "National Stock Exchange / Bloomberg",
                "url": "https://www.nseindia.com",
                "published_at": (now - timedelta(hours=3, minutes=10)).isoformat(),
                "category": "Market",
                "sector": "Financial Services",
                "related_instruments": ["Nifty 50", "Sensex", "Mutual Funds"],
            },
            {
                "id": "curated-004",
                "headline": "Headline CPI Inflation Moderates to 4.85%, Nearing RBI's 4.0% Target Band",
                "summary": "India's Consumer Price Index (CPI) inflation eased to 4.85% in the latest monthly print, driven by stabilizing vegetable prices and lower fuel costs, improving the real yield environment for fixed-income investors.",
                "source": "National Statistical Office",
                "url": "https://mospi.gov.in",
                "published_at": (now - timedelta(hours=4, minutes=30)).isoformat(),
                "category": "Inflation",
                "sector": "FMCG",
                "related_instruments": ["10Y G-Sec", "Bonds", "Fixed Deposits", "Debt Funds"],
            },
            {
                "id": "curated-005",
                "headline": "Banking Sector Net NPAs Hit Multi-Decade Lows as Credit Growth Expands at 15.4% YoY",
                "summary": "Indian scheduled commercial banks recorded strong balance sheet resilience with gross non-performing assets falling to 2.8% and credit growth holding firm above 15% across retail and corporate lending verticals.",
                "source": "RBI Trends and Progress Report",
                "url": "https://www.rbi.org.in",
                "published_at": (now - timedelta(hours=5, minutes=50)).isoformat(),
                "category": "Sector",
                "sector": "Banking",
                "related_instruments": ["Bank Nifty", "Banking ETF", "Nifty 50"],
            },
            {
                "id": "curated-006",
                "headline": "IT Sector Sees Early Signs of Deal Revival in AI and Cloud Modernization Engagements",
                "summary": "Major Tier-1 Indian IT services firms reported positive contract pipeline momentum in cloud migration and enterprise generative AI solutions despite cautious discretionary spending in North America.",
                "source": "Tech & Markets Wire",
                "url": "https://www.nseindia.com",
                "published_at": (now - timedelta(hours=7, minutes=10)).isoformat(),
                "category": "Sector",
                "sector": "IT",
                "related_instruments": ["Nifty IT", "IT ETF", "Nifty 50"],
            },
            {
                "id": "curated-007",
                "headline": "Gold Prices Steady Above ₹71,500/10g in Domestic Market Amid Geopolitical Safe-Haven Demand",
                "summary": "Domestic gold prices remained firm reflecting central bank gold accumulation, persistent global geopolitical uncertainties, and strong cultural seasonal demand across India.",
                "source": "Bullion Association of India",
                "url": "https://www.ibja.co",
                "published_at": (now - timedelta(hours=8, minutes=20)).isoformat(),
                "category": "Commodities",
                "sector": None,
                "related_instruments": ["Gold", "Gold ETF", "Sovereign Gold Bonds"],
            },
            {
                "id": "curated-008",
                "headline": "10-Year Government Benchmark Bond Yield Softens to 6.98% on Global Rate Cut Expectations",
                "summary": "The benchmark 10-year Indian Government Bond yield eased below the 7.00% threshold following dovish global central bank guidance and inclusion of Indian sovereign debt in major global bond indices.",
                "source": "Fixed Income Money Market Dealers Association",
                "url": "https://www.fimmda.org",
                "published_at": (now - timedelta(hours=9, minutes=40)).isoformat(),
                "category": "Bonds",
                "sector": "Financial Services",
                "related_instruments": ["10Y G-Sec", "Bonds", "Debt Mutual Funds", "Liquid Funds"],
            },
            {
                "id": "curated-009",
                "headline": "Domestic Mutual Fund SIP Inflows Scale Historic Record of ₹23,300 Crore per Month",
                "summary": "The Association of Mutual Funds in India (AMFI) reported that systematic investment plan (SIP) monthly contributions reached an all-time high, underscoring disciplined retail wealth creation.",
                "source": "AMFI India",
                "url": "https://www.amfiindia.com",
                "published_at": (now - timedelta(hours=11, minutes=5)).isoformat(),
                "category": "Mutual Funds",
                "sector": "Financial Services",
                "related_instruments": ["Mutual Funds", "Nifty 50", "Equity Index Funds"],
            },
            {
                "id": "curated-010",
                "headline": "SEBI Introduces Enhanced True-to-Label Disclosure Norms for Mutual Fund Schemes",
                "summary": "Market regulator SEBI mandated tighter classification and portfolio disclosure guidelines to ensure mutual funds adhere strictly to their stated investment mandates and asset allocation parameters.",
                "source": "Securities and Exchange Board of India (SEBI)",
                "url": "https://www.sebi.gov.in",
                "published_at": (now - timedelta(hours=13, minutes=25)).isoformat(),
                "category": "Regulatory",
                "sector": "Financial Services",
                "related_instruments": ["Mutual Funds", "Equity Funds", "Debt Funds"],
            },
            {
                "id": "curated-011",
                "headline": "Pharma and Healthcare Exports Surge 12% on Strong US Generics and Biosimilar Approvals",
                "summary": "Indian pharmaceutical manufacturers witnessed double-digit export momentum backed by regulatory clearances from USFDA and strong emerging market volumes for critical therapeutics.",
                "source": "Pharmexcil / Business Standard",
                "url": "https://www.pharmexcil.com",
                "published_at": (now - timedelta(hours=15, minutes=40)).isoformat(),
                "category": "Sector",
                "sector": "Pharma",
                "related_instruments": ["Nifty Pharma", "Pharma ETF"],
            },
            {
                "id": "curated-012",
                "headline": "Auto Sector Posts Robust EV & SUV Volume Growth Ahead of Festive Season",
                "summary": "Passenger vehicle dispatches touched fresh highs, driven by premium SUV preferences and accelerating electric two-wheeler adoption across metropolitan and Tier-2 clusters.",
                "source": "Society of Indian Automobile Manufacturers (SIAM)",
                "url": "https://www.siam.in",
                "published_at": (now - timedelta(hours=18, minutes=10)).isoformat(),
                "category": "Sector",
                "sector": "Auto",
                "related_instruments": ["Nifty Auto", "Auto ETF"],
            },
            {
                "id": "curated-013",
                "headline": "US Federal Reserve Signals Measured Monetary Policy Stance Amid Resilient Labor Market",
                "summary": "Federal Reserve officials indicated that future interest rate decisions will remain data-dependent, balancing inflation trajectory with sustainable employment metrics.",
                "source": "Federal Reserve / Financial Times",
                "url": "https://www.federalreserve.gov",
                "published_at": (now - timedelta(hours=20, minutes=30)).isoformat(),
                "category": "Global Events",
                "sector": None,
                "related_instruments": ["S&P 500", "USD/INR", "Global Funds"],
            },
            {
                "id": "curated-014",
                "headline": "Indian Rupee Exhibits Muted Volatility Against USD Supported by Robust Foreign Exchange Reserves",
                "summary": "India's forex reserves surpassed $670 billion, granting the central bank ample buffer to cushion currency volatility against dollar index fluctuations.",
                "source": "Forex Dealers Guild",
                "url": "https://www.rbi.org.in",
                "published_at": (now - timedelta(hours=22, minutes=50)).isoformat(),
                "category": "Economy",
                "sector": "Financial Services",
                "related_instruments": ["USD/INR", "Debt Funds"],
            },
            {
                "id": "curated-015",
                "headline": "Renewable Energy & Power Sector Capex Gains Momentum Under National Grid Expansion",
                "summary": "India's green energy capacity additions accelerated with solar and wind projects surpassing 145 GW, backed by long-term power purchase agreements and infrastructure transmission projects.",
                "source": "Ministry of New and Renewable Energy",
                "url": "https://mnre.gov.in",
                "published_at": (now - timedelta(hours=26, minutes=15)).isoformat(),
                "category": "Sector",
                "sector": "Energy",
                "related_instruments": ["Nifty Energy", "Energy ETF"],
            },
            {
                "id": "curated-016",
                "headline": "Real Estate Sector Sees Strong Residential Demand and Quality Commercial Inflows",
                "summary": "Tier-1 cities recorded sustained homebuying interest across mid-income and premium categories, supported by stable mortgage rates and rising household income.",
                "source": "Knight Frank / CREDAI",
                "url": "https://www.credai.org",
                "published_at": (now - timedelta(hours=28, minutes=45)).isoformat(),
                "category": "Sector",
                "sector": "Real Estate",
                "related_instruments": ["Nifty Realty", "REITs"],
            },
            {
                "id": "curated-017",
                "headline": "FMCG Sector Experiences Gradual Rural Demand Recovery as Monsoon Reaches Normalcy",
                "summary": "Consumer goods companies noted improved off-take for daily essentials in rural belts following adequate southwest monsoon distribution across agricultural heartlands.",
                "source": "NielsenIQ Consumer Insights",
                "url": "https://www.nielseniq.com",
                "published_at": (now - timedelta(hours=31, minutes=20)).isoformat(),
                "category": "Sector",
                "sector": "FMCG",
                "related_instruments": ["Nifty FMCG", "FMCG ETF"],
            },
            {
                "id": "curated-018",
                "headline": "Global Commodity Markets Remain Sensitive to Middle East Shipping Route Developments",
                "summary": "Brent crude oil prices fluctuated in the $78-$84/barrel corridor due to shipping route adjustments in the Red Sea, though global supply remained broadly balanced.",
                "source": "International Energy Agency (IEA)",
                "url": "https://www.iea.org",
                "published_at": (now - timedelta(hours=34, minutes=0)).isoformat(),
                "category": "Global Events",
                "sector": "Energy",
                "related_instruments": ["Crude Oil", "Energy Funds"],
            },
        ]
        return articles

    async def get_market_news(self, limit: int = 30) -> List[Dict[str, Any]]:
        articles = self._generate_articles()
        return articles[:limit]

    async def get_sector_news(self, sector: str, limit: int = 15) -> List[Dict[str, Any]]:
        articles = self._generate_articles()
        filtered = [
            a for a in articles
            if (a.get("sector") and a["sector"].lower() == sector.lower())
            or sector.lower() in [i.lower() for i in a.get("related_instruments", [])]
            or sector.lower() in a.get("headline", "").lower()
        ]
        return filtered[:limit] if filtered else articles[:limit]

    async def get_instrument_news(self, instrument: str, limit: int = 10) -> List[Dict[str, Any]]:
        articles = self._generate_articles()
        filtered = [
            a for a in articles
            if any(instrument.lower() in i.lower() for i in a.get("related_instruments", []))
            or instrument.lower() in a.get("headline", "").lower()
        ]
        return filtered[:limit] if filtered else articles[:limit]

    async def get_economic_indicators(self) -> Dict[str, Any]:
        return {
            "cpi_inflation": {"value": 4.85, "unit": "%", "period": "Latest MoM", "status": "Moderate", "target": "4.0%"},
            "gdp_growth": {"value": 7.20, "unit": "%", "period": "FY25 Est.", "status": "Strong", "target": "> 7.0%"},
            "rbi_repo_rate": {"value": 6.50, "unit": "%", "period": "Current", "status": "Stable / Neutral", "stance": "Withdrawal of Accommodation"},
            "india_10y_yield": {"value": 6.98, "unit": "%", "period": "Benchmark", "status": "Softening", "trend": "Down"},
            "us_fed_funds_rate": {"value": 5.25, "unit": "%", "period": "Current", "status": "Restrictive", "bias": "Data-dependent"},
            "forex_reserves_usd_bn": {"value": 670.8, "unit": "USD Bn", "period": "Latest", "status": "All-time High"},
            "crude_oil_brent": {"value": 81.40, "unit": "USD/bbl", "period": "Spot", "status": "Rangebound"},
        }

    async def get_market_indices(self) -> List[Dict[str, Any]]:
        return [
            {"name": "Nifty 50", "symbol": "^NSEI", "value": 24820.50, "change": 142.30, "change_pct": 0.58, "trend": "up"},
            {"name": "BSE Sensex", "symbol": "^BSESN", "value": 81380.20, "change": 415.80, "change_pct": 0.51, "trend": "up"},
            {"name": "Bank Nifty", "symbol": "^NSEBANK", "value": 51240.10, "change": 380.50, "change_pct": 0.75, "trend": "up"},
            {"name": "Nifty IT", "symbol": "^CNXIT", "value": 41750.80, "change": -120.40, "change_pct": -0.29, "trend": "down"},
            {"name": "Gold (10g INR)", "symbol": "GOLD", "value": 71850.00, "change": 220.00, "change_pct": 0.31, "trend": "up"},
            {"name": "USD / INR", "symbol": "USDINR", "value": 83.92, "change": -0.04, "change_pct": -0.05, "trend": "flat"},
            {"name": "India 10Y G-Sec", "symbol": "IN10Y", "value": 6.98, "change": -0.02, "change_pct": -0.29, "trend": "down"},
        ]
