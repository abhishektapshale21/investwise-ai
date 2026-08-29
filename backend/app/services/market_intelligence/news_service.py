"""
news_service.py

Orchestrates news retrieval, deduplication, classification, sentiment evaluation,
personalized filtering, and portfolio impact assessment.
"""

from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session

from app.core.config import settings
from app.services.market_intelligence.cache_service import market_cache
from app.services.market_intelligence.providers.factory import get_market_news_provider
from app.services.market_intelligence.news_classifier import (
    classify_category,
    classify_sector,
    extract_related_instruments,
    calculate_importance_score,
)
from app.services.market_intelligence.sentiment_analyzer import sentiment_analyzer
from app.models.market import MarketNews, NewsSentiment


class NewsService:
    """
    Core news processing service.
    """

    async def fetch_and_process_news(self, limit: int = 40, use_cache: bool = True) -> List[Dict[str, Any]]:
        """
        Fetches raw news, deduplicates, classifies, scores importance,
        evaluates financial sentiment, and standardizes schema.
        """
        cache_key = f"processed_news_{limit}"
        if use_cache:
            cached = market_cache.get(cache_key)
            if cached is not None:
                return cached

        provider = get_market_news_provider()
        try:
            raw_articles = await provider.get_market_news(limit=limit)
        except Exception:
            raw_articles = await provider.fallback.get_market_news(limit=limit) if hasattr(provider, "fallback") else []

        seen_headlines = set()
        processed_articles: List[Dict[str, Any]] = []

        for idx, raw in enumerate(raw_articles):
            headline = raw.get("headline", "").strip()
            summary = raw.get("summary", "").strip()
            if not headline or headline.lower() in seen_headlines:
                continue
            seen_headlines.add(headline.lower())

            # 1. Classification & Instruments
            category = classify_category(headline, summary, raw.get("category"))
            sector = classify_sector(headline, summary, raw.get("sector"))
            instruments = extract_related_instruments(headline, summary, raw.get("related_instruments"))

            # 2. Importance Scoring
            importance_score, impact_level = calculate_importance_score(
                headline=headline,
                summary=summary,
                source=raw.get("source", "Market Wire"),
                category=category,
                published_at=raw.get("published_at"),
                related_instruments=instruments,
            )

            # 3. Sentiment Analysis
            sentiment_res = sentiment_analyzer.analyze_article_text(headline, summary)

            # 4. Standardized Normalized Schema
            article_id = raw.get("id") or f"news-{idx+1}"
            processed_item = {
                "id": str(article_id),
                "headline": headline,
                "summary": summary,
                "source": raw.get("source", "Financial News"),
                "url": raw.get("url", ""),
                "published_at": raw.get("published_at") or datetime.now(timezone.utc).isoformat(),
                "category": category,
                "related_sector": sector or "Broad Market",
                "sector": sector,
                "related_instruments": instruments,
                "sentiment": sentiment_res["sentiment_label"],
                "sentiment_score": sentiment_res["sentiment_score"],
                "discrete_score": sentiment_res["discrete_score"],
                "confidence": sentiment_res["confidence"],
                "impact_level": impact_level,
                "importance_score": importance_score,
            }
            processed_articles.append(processed_item)

        # Sort by importance_score descending, then published_at
        processed_articles.sort(key=lambda x: (x["importance_score"], x["published_at"]), reverse=True)

        ttl = settings.MARKET_CACHE_NEWS_TTL_MINUTES * 60
        market_cache.set(cache_key, processed_articles, ttl)
        return processed_articles

    async def get_personalized_news(
        self,
        user_investments: Optional[List[Dict[str, Any]]] = None,
        strategic_allocation: Optional[Dict[str, Any]] = None,
        risk_tolerance: Optional[str] = "moderate",
        limit: int = 15,
    ) -> List[Dict[str, Any]]:
        """
        Prioritizes market news based on user's portfolio holdings, strategic allocation,
        goals, and risk profile.
        """
        articles = await self.fetch_and_process_news(limit=50)

        # Determine user asset & sector interests
        user_holdings = {i.get("category", "").lower() for i in (user_investments or [])}
        user_pcts = (strategic_allocation or {}).get("percentages", {})

        has_equity = "mutual_fund" in user_holdings or "stocks" in user_holdings or user_pcts.get("equity", 0) > 0
        has_debt = "fixed_deposit" in user_holdings or "ppf_epf" in user_holdings or user_pcts.get("debt", 0) > 0
        has_gold = "gold" in user_holdings or user_pcts.get("gold", 0) > 0

        scored_articles = []
        for a in articles:
            relevance_score = a["importance_score"]  # base importance (0-100)
            instruments_lower = [i.lower() for i in a.get("related_instruments", [])]
            cat = a.get("category", "")
            sector = (a.get("sector") or "").lower()

            # Boost relevant equity articles
            if has_equity and (cat in ("Market", "Sector", "Company", "Mutual Funds") or any("nifty" in i or "sensex" in i for i in instruments_lower)):
                relevance_score += 25

            # Boost relevant debt / interest rate articles
            if has_debt and (cat in ("RBI", "Interest Rates", "Inflation", "Bonds") or any("g-sec" in i or "bond" in i or "debt" in i for i in instruments_lower)):
                relevance_score += 25

            # Boost gold articles
            if has_gold and (cat == "Commodities" or any("gold" in i for i in instruments_lower)):
                relevance_score += 30

            # Boost high risk sensitivity if conservative
            if risk_tolerance == "conservative" and cat in ("Inflation", "Interest Rates", "RBI"):
                relevance_score += 15

            scored_articles.append((relevance_score, a))

        scored_articles.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in scored_articles[:limit]]

    def calculate_portfolio_news_impact(
        self,
        articles: List[Dict[str, Any]],
        user_investments: Optional[List[Dict[str, Any]]] = None,
        strategic_allocation: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Assesses news impact on specific asset classes and user holdings.
        Uses strictly prudent, non-speculative language ("May affect", "Could impact", "Potential risk").
        """
        user_holdings = {i.get("category", "").lower() for i in (user_investments or [])}
        user_pcts = (strategic_allocation or {}).get("percentages", {})

        has_equity = "mutual_fund" in user_holdings or "stocks" in user_holdings or user_pcts.get("equity", 50) > 0
        has_debt = "fixed_deposit" in user_holdings or "ppf_epf" in user_holdings or user_pcts.get("debt", 30) > 0
        has_gold = "gold" in user_holdings or user_pcts.get("gold", 10) > 0

        impacts: List[Dict[str, Any]] = []

        # Filter to top important articles
        candidate_articles = [a for a in articles if a.get("importance_score", 0) >= 60][:8]
        if not candidate_articles:
            candidate_articles = articles[:5]

        for a in candidate_articles:
            headline = a.get("headline", "")
            cat = a.get("category", "")
            sector = a.get("sector")
            sentiment_score = a.get("sentiment_score", 0.0)
            instruments = a.get("related_instruments", [])

            affected_assets = []
            relevance = "Medium"
            explanation = ""

            # Determine affected asset classes
            if cat in ("Market", "Sector", "Company", "Mutual Funds") or any("nifty" in i.lower() for i in instruments):
                affected_assets.append("Equity")
                if has_equity:
                    relevance = "High"

            if cat in ("RBI", "Interest Rates", "Inflation", "Bonds") or any("g-sec" in i.lower() or "bond" in i.lower() for i in instruments):
                affected_assets.append("Debt")
                if has_debt:
                    relevance = "High"

            if cat == "Commodities" or any("gold" in i.lower() for i in instruments):
                affected_assets.append("Gold")
                if has_gold:
                    relevance = "High"

            if not affected_assets:
                affected_assets.append("Equity")

            # Determine impact direction
            if sentiment_score > 0.15:
                direction = "positive"
            elif sentiment_score < -0.15:
                direction = "negative"
            else:
                direction = "neutral"

            # Prudent educational explanation
            assets_str = " and ".join(affected_assets)
            if cat == "RBI" or cat == "Interest Rates":
                explanation = (
                    f"Policy rate stances may affect debt yields and borrowing costs. "
                    f"Historical data suggests fixed-income funds and equity valuations could experience short-term adjustments."
                )
            elif cat == "Inflation":
                explanation = (
                    f"Inflation trajectories may influence real purchasing power and monetary policy. "
                    f"A balanced multi-asset allocation could help cushion against inflation fluctuations."
                )
            elif cat == "Mutual Funds":
                explanation = (
                    f"Sustained domestic SIP inflows provide structural support to Indian equities, "
                    f"reinforcing the benefit of long-term systematic investing."
                )
            elif sector == "Banking":
                explanation = (
                    f"Banking balance sheet health has a strong historical relationship with broader index stability, "
                    f"which could positively support your equity allocation."
                )
            elif cat == "Commodities" or "Gold" in affected_assets:
                explanation = (
                    f"Gold price movements may provide a non-correlated hedge against currency volatility "
                    f"and geopolitical uncertainty for your strategic gold allocation."
                )
            else:
                explanation = (
                    f"This market development may influence sentiment across {assets_str} investments. "
                    f"Adhering to your planned strategic asset allocation remains the recommended approach."
                )

            impacts.append({
                "headline": headline,
                "source": a.get("source", ""),
                "affected_assets": affected_assets,
                "affected_sectors": [sector] if sector else ["Broad Market"],
                "impact_direction": direction,
                "portfolio_relevance": relevance,
                "confidence": a.get("confidence", 0.78),
                "explanation": explanation,
            })

        return impacts


news_service = NewsService()
