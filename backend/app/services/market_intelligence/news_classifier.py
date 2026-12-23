"""
news_classifier.py

Automated news categorizer, sector/instrument tagger, and importance scorer.
"""

import re
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional, Tuple


CATEGORIES = [
    "Market",
    "Economy",
    "Interest Rates",
    "Inflation",
    "RBI",
    "Company",
    "Sector",
    "Mutual Funds",
    "Bonds",
    "Commodities",
    "Global Events",
    "Regulatory",
]

SECTORS = [
    "Banking",
    "IT",
    "Pharma",
    "FMCG",
    "Energy",
    "Auto",
    "Infrastructure",
    "Real Estate",
    "Financial Services",
]

# Keyword rules for categorization
CATEGORY_KEYWORDS = {
    "RBI": ["rbi", "reserve bank", "monetary policy", "repo rate", "reverse repo", "mpc", "governor shaktikanta", "cash reserve ratio", "crr", "slr"],
    "Inflation": ["inflation", "cpi", "wpi", "consumer price index", "wholesale price", "price rise", "cost of living", "deflation", "food inflation"],
    "Interest Rates": ["interest rate", "repo rate", "rate hike", "rate cut", "fed funds", "borrowing cost", "yield curve", "tightening", "easing cycle"],
    "Economy": ["gdp", "economic growth", "fiscal deficit", "current account deficit", "cad", "industrial output", "iip", "rupee", "forex reserves", "export", "import"],
    "Regulatory": ["sebi", "circular", "regulation", "compliance", "mandatory disclosure", "taxation", "stt", "capital gains tax", "investor protection"],
    "Mutual Funds": ["mutual fund", "sip", "amfi", "nav", "asset management", "etf", "index fund", "fund manager", "expense ratio", "inflows"],
    "Bonds": ["bond", "g-sec", "treasury", "yield", "government security", "sovereign", "debt fund", "fixed income", "corporate bond"],
    "Commodities": ["gold", "silver", "crude oil", "brent", "petroleum", "natural gas", "metals", "bullion", "commodity"],
    "Global Events": ["federal reserve", "fed", "wall street", "s&p 500", "nasdaq", "european central bank", "ecb", "global markets", "geopolitical", "tariffs", "middle east"],
    "Sector": ["sector", "industry", "banking", "pharma", "information technology", "automotive", "realty", "power grid"],
    "Company": ["quarterly results", "earnings", "profit surges", "q1", "q2", "q3", "q4", "revenue", "ceo", "merger", "acquisition", "dividend"],
    "Market": ["nifty", "sensex", "stock market", "indices", "rally", "selloff", "bullish", "bearish", "equities", "dalal street", "all-time high", "correction"],
}

SECTOR_KEYWORDS = {
    "Banking": ["bank", "banking", "npa", "credit growth", "lending", "deposits", "hdfc", "icici", "sbi", "axis", "kotak", "bank nifty"],
    "IT": ["it sector", "information technology", "software", "tcs", "infosys", "wipro", "hcl", "tech mahindra", "cloud", "saas", "generative ai", "nifty it"],
    "Pharma": ["pharma", "pharmaceutical", "drug", "healthcare", "usfda", "sun pharma", "dr reddy", "cipla", "generics", "biosimilar", "nifty pharma"],
    "FMCG": ["fmcg", "consumer goods", "hul", "itc", "nestle", "dabur", "britannia", "rural demand", "staples", "nifty fmcg"],
    "Energy": ["energy", "oil", "gas", "power", "solar", "renewable", "reliance", "ongc", "ntpc", "tata power", "grid", "nifty energy"],
    "Auto": ["auto", "automotive", "vehicles", "maruti", "tata motors", "mahindra", "ev", "electric vehicles", "two-wheeler", "suv", "nifty auto"],
    "Infrastructure": ["infrastructure", "infra", "construction", "roads", "railways", "l&t", "cement", "ports", "capex"],
    "Real Estate": ["real estate", "realty", "housing", "property", "residential", "commercial", "dlf", "godrej properties", "reits", "nifty realty"],
    "Financial Services": ["financial services", "nbfc", "insurance", "fintech", "bajaj finance", "lic", "brokerage", "amc", "wealth management"],
}

INSTRUMENT_KEYWORDS = {
    "Nifty 50": ["nifty", "nifty 50", "large cap", "benchmark index", "dalal street"],
    "Sensex": ["sensex", "bse", "bombay stock exchange"],
    "Bank Nifty": ["bank nifty", "banking index", "private banks", "psu banks"],
    "Nifty IT": ["nifty it", "it index", "tech stocks"],
    "Gold": ["gold", "bullion", "yellow metal", "sovereign gold bond", "sgb", "gold etf"],
    "10Y G-Sec": ["10-year yield", "10y g-sec", "government bond", "sovereign yield", "benchmark bond"],
    "USD/INR": ["rupee", "usd/inr", "dollar index", "forex"],
    "Debt Funds": ["debt fund", "liquid fund", "corporate bond fund", "fixed deposit", "fixed income"],
    "Mutual Funds": ["mutual fund", "sip", "equity fund", "hybrid fund"],
}


def classify_category(headline: str, summary: str, current_category: Optional[str] = None) -> str:
    """
    Classifies a news article into one of the canonical categories.
    """
    if current_category and current_category in CATEGORIES and current_category != "Market":
        return current_category

    text = f"{headline} {summary}".lower()

    # Prioritize specific macro categories before generic 'Market'
    for category in ["RBI", "Inflation", "Interest Rates", "Regulatory", "Mutual Funds", "Bonds", "Commodities", "Economy", "Global Events", "Sector", "Company"]:
        keywords = CATEGORY_KEYWORDS.get(category, [])
        for kw in keywords:
            if re.search(r"\b" + re.escape(kw) + r"\b", text):
                return category

    return "Market"


def classify_sector(headline: str, summary: str, current_sector: Optional[str] = None) -> Optional[str]:
    """
    Detects the primary related sector if applicable.
    """
    if current_sector and current_sector in SECTORS:
        return current_sector

    text = f"{headline} {summary}".lower()
    for sector, keywords in SECTOR_KEYWORDS.items():
        for kw in keywords:
            if re.search(r"\b" + re.escape(kw) + r"\b", text):
                return sector

    return None


def extract_related_instruments(headline: str, summary: str, existing_instruments: Optional[List[str]] = None) -> List[str]:
    """
    Extracts relevant financial instruments mentioned or affected.
    """
    found = set(existing_instruments or [])
    text = f"{headline} {summary}".lower()

    for instrument, keywords in INSTRUMENT_KEYWORDS.items():
        for kw in keywords:
            if re.search(r"\b" + re.escape(kw) + r"\b", text):
                found.add(instrument)
                break

    # If no instrument found, default to Nifty 50
    if not found:
        found.add("Nifty 50")

    return sorted(list(found))


def calculate_importance_score(
    headline: str,
    summary: str,
    source: str,
    category: str,
    published_at: Optional[str] = None,
    related_instruments: Optional[List[str]] = None,
) -> Tuple[int, str]:
    """
    Calculates an importance score from 0 to 100 based on:
      1. Recency (0-20 pts)
      2. Source Credibility (0-25 pts)
      3. Economic & Regulatory Impact (0-35 pts)
      4. Market Breadth & Systemic Relevance (0-20 pts)

    Returns (score: int, impact_level: str)
      0-30: Low
      31-60: Medium
      61-80: High
      81-100: Critical
    """
    score = 0
    text = f"{headline} {summary}".lower()
    src = source.lower()

    # 1. Source Credibility (0-25 pts)
    if any(k in src for k in ["reserve bank", "rbi", "sebi", "ministry", "federal reserve", "fed", "nso", "mospi"]):
        score += 25
    elif any(k in src for k in ["bloomberg", "reuters", "nse", "bse", "amfi", "fimmda", "iea"]):
        score += 20
    elif any(k in src for k in ["financial times", "economic times", "livemint", "business standard"]):
        score += 17
    else:
        score += 12

    # 2. Economic & Regulatory Significance (0-35 pts)
    if category in ["RBI", "Interest Rates", "Regulatory", "Inflation"]:
        score += 32
    elif category in ["Economy", "Bonds", "Global Events"]:
        score += 26
    elif category in ["Mutual Funds", "Market"]:
        score += 22
    elif category == "Sector":
        score += 18
    else:
        score += 12

    # High-impact buzzwords booster
    high_impact_words = ["repo rate", "rate cut", "rate hike", "gdp growth", "cpi inflation", "record high", "all-time high", "true-to-label", "mandate", "crude shock", "systemic"]
    if any(w in text for w in high_impact_words):
        score += 8

    # 3. Market Breadth / Related Instruments (0-20 pts)
    instruments = related_instruments or []
    if len(instruments) >= 3:
        score += 18
    elif len(instruments) == 2:
        score += 14
    elif len(instruments) == 1:
        score += 10
    else:
        score += 6

    # 4. Recency (0-20 pts)
    if published_at:
        try:
            # Handle ISO string
            pub_dt = datetime.fromisoformat(published_at.replace("Z", "+00:00"))
            now_dt = datetime.now(timezone.utc)
            if pub_dt.tzinfo is None:
                pub_dt = pub_dt.replace(tzinfo=timezone.utc)
            diff_hours = (now_dt - pub_dt).total_seconds() / 3600.0
            if diff_hours <= 6:
                score += 17
            elif diff_hours <= 12:
                score += 13
            elif diff_hours <= 24:
                score += 9
            else:
                score += 4
        except Exception:
            score += 10
    else:
        score += 10

    # Cap score at 100
    score = min(100, max(0, score))

    if score >= 81:
        level = "Critical"
    elif score >= 61:
        level = "High"
    elif score >= 31:
        level = "Medium"
    else:
        level = "Low"

    return score, level
