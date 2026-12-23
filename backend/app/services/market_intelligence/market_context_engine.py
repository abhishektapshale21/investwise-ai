"""
market_context_engine.py

Synthesizes macroeconomic indicators, news sentiment, sector trends, inflation,
and interest rates into a unified Market Context with Market Regime, Risk Level,
and Tactical Insights.
"""

from datetime import datetime, timezone
from typing import Dict, List, Any, Optional

from app.core.config import settings
from app.services.market_intelligence.cache_service import market_cache
from app.services.market_intelligence.news_service import news_service
from app.services.market_intelligence.sentiment_analyzer import sentiment_analyzer
from app.services.market_intelligence.sector_analyzer import sector_analyzer
from app.services.market_intelligence.market_data_service import market_data_service


class MarketContextEngine:
    """
    Combines live market signals into holistic market regime & tactical insights.
    """

    async def get_market_context(self, use_cache: bool = True) -> Dict[str, Any]:
        """
        Synthesizes overall market intelligence context.
        """
        cache_key = "market_context_overview"
        if use_cache:
            cached = market_cache.get(cache_key)
            if cached is not None:
                return cached

        try:
            articles = await news_service.fetch_and_process_news(limit=30, use_cache=use_cache)
            sentiment_summary = sentiment_analyzer.aggregate_market_sentiment(articles)
            sectors_summary = sector_analyzer.analyze_sectors(articles)
            indicators = await market_data_service.get_economic_indicators()
            indices = await market_data_service.get_market_indices()
            asset_sentiment = sentiment_analyzer.compute_asset_class_sentiment(articles)

            sentiment_score = sentiment_summary.get("sentiment_score", 0.0)

            # Determine Market Regime
            # Possible: Strong Bullish, Bullish, Neutral, Cautiously Bullish, Cautiously Bearish, Bearish, High Volatility
            if sentiment_score >= 0.45:
                market_regime = "Strong Bullish"
                market_risk_level = "Medium"
            elif sentiment_score >= 0.20:
                market_regime = "Cautiously Bullish"
                market_risk_level = "Medium"
            elif sentiment_score >= 0.05:
                market_regime = "Bullish"
                market_risk_level = "Low"
            elif sentiment_score <= -0.45:
                market_regime = "Bearish"
                market_risk_level = "High"
            elif sentiment_score <= -0.20:
                market_regime = "Cautiously Bearish"
                market_risk_level = "High"
            else:
                market_regime = "Neutral"
                market_risk_level = "Low"

            # Check for high volatility signals (e.g. index drop or crude spikes)
            nifty_item = next((idx for idx in indices if "nifty 50" in idx["name"].lower()), None)
            if nifty_item and abs(nifty_item.get("change_pct", 0)) > 1.8:
                market_regime = "High Volatility"
                market_risk_level = "High"

            # Positive Factors
            positive_factors = list(sentiment_summary.get("top_positive_themes", []))
            if indicators.get("gdp_growth", {}).get("value", 0) >= 7.0:
                positive_factors.append(f"Resilient GDP Growth (~{indicators['gdp_growth']['value']}%)")
            if indicators.get("cpi_inflation", {}).get("value", 10) <= 5.0:
                positive_factors.append(f"Moderate CPI Inflation (~{indicators['cpi_inflation']['value']}%)")
            positive_factors = list(dict.fromkeys(positive_factors))[:5]

            # Negative Factors
            negative_factors = list(sentiment_summary.get("top_negative_themes", []))
            if indicators.get("rbi_repo_rate", {}).get("value", 0) >= 6.5:
                negative_factors.append(f"Restrictive Repo Rate ({indicators['rbi_repo_rate']['value']}%)")
            negative_factors = list(dict.fromkeys(negative_factors))[:4]

            # Important News items (top 5 by importance)
            important_news = [
                {
                    "id": a["id"],
                    "headline": a["headline"],
                    "summary": a["summary"],
                    "source": a["source"],
                    "url": a.get("url", ""),
                    "published_at": a["published_at"],
                    "category": a["category"],
                    "sector": a.get("sector"),
                    "sentiment": a["sentiment"],
                    "sentiment_score": a["sentiment_score"],
                    "importance_score": a["importance_score"],
                    "impact_level": a["impact_level"],
                }
                for a in articles[:6]
            ]

            # Investment Context Points
            investment_context = [
                f"Market Regime is classified as '{market_regime}' with overall sentiment score of {sentiment_score:+0.2f}.",
                "Strategic asset allocations are designed for long-term compounding and should not be modified due to short-term news sentiment.",
                "Systematic Investment Plans (SIPs) and rupee-cost averaging remain the most robust approach through varied market cycles.",
                f"Debt asset class context: 10Y Benchmark Yield is at {indicators.get('india_10y_yield', {}).get('value', 6.98)}%, offering stable real yields over inflation.",
            ]

            result = {
                "market_regime": market_regime,
                "overall_sentiment": sentiment_summary.get("overall_market_sentiment", "Cautiously Positive"),
                "sentiment_score": sentiment_score,
                "confidence": sentiment_summary.get("confidence", 0.78),
                "market_risk_level": market_risk_level,
                "positive_factors": positive_factors,
                "negative_factors": negative_factors,
                "major_risks": sentiment_summary.get("major_risks", []),
                "important_news": important_news,
                "investment_context": investment_context,
                "economic_indicators": indicators,
                "market_indices": indices,
                "asset_class_sentiment": asset_sentiment,
                "sector_sentiment": sectors_summary,
                "is_live": True,
                "generated_at": datetime.now(timezone.utc).isoformat(),
            }

            ttl = settings.MARKET_CACHE_SENTIMENT_TTL_MINUTES * 60
            market_cache.set(cache_key, result, ttl)
            return result

        except Exception as e:
            # Resilient fallback
            fallback = market_cache.get_stale_fallback(cache_key)
            if fallback is not None:
                return fallback

            return {
                "market_regime": "Neutral",
                "overall_sentiment": "Neutral",
                "sentiment_score": 0.0,
                "confidence": 0.70,
                "market_risk_level": "Medium",
                "positive_factors": ["Long-term domestic economic growth", "Disciplined retail SIP investments"],
                "negative_factors": ["Global market volatility"],
                "major_risks": ["Intermittent macroeconomic adjustments"],
                "important_news": [],
                "investment_context": [
                    "Live market context is temporarily unavailable. Your core financial plan remains available.",
                    "Stick to your planned long-term asset allocation based on your age and risk goals.",
                ],
                "economic_indicators": {},
                "market_indices": [],
                "asset_class_sentiment": {},
                "sector_sentiment": [],
                "is_live": False,
                "fallback_message": "Live market context is temporarily unavailable. Your core financial plan remains available.",
                "generated_at": datetime.now(timezone.utc).isoformat(),
            }

    def get_sync_market_context(self, use_cache: bool = True) -> Dict[str, Any]:
        """
        Synchronous helper for getting market context.
        Uses cached data if present or falls back cleanly to curated provider data.
        """
        cache_key = "market_context_overview"
        if use_cache:
            cached = market_cache.get(cache_key)
            if cached is not None:
                return cached

        try:
            import asyncio
            try:
                loop = asyncio.get_running_loop()
                # Running in an active loop
                fallback = market_cache.get_stale_fallback(cache_key)
                if fallback:
                    return fallback
            except RuntimeError:
                # No active loop, we can proceed with synchronous direct generation
                pass

            # Synchronous direct generation
            from app.services.market_intelligence.providers.curated_provider import CuratedMarketNewsProvider
            provider = CuratedMarketNewsProvider()
            raw_articles = provider._generate_articles()

            analyzed = []
            for raw in raw_articles:
                s_res = sentiment_analyzer.analyze_article_text(raw["headline"], raw["summary"])
                analyzed.append({
                    **raw,
                    "sentiment": s_res["sentiment_label"],
                    "sentiment_score": s_res["sentiment_score"],
                    "discrete_score": s_res["discrete_score"],
                    "confidence": s_res["confidence"],
                    "importance_score": 75,
                    "impact_level": "High",
                })

            sent_summary = sentiment_analyzer.aggregate_market_sentiment(analyzed)
            sec_summary = sector_analyzer.analyze_sectors(analyzed)

            result = {
                "market_regime": "Cautiously Bullish" if sent_summary["sentiment_score"] >= 0.20 else "Neutral",
                "overall_sentiment": sent_summary.get("overall_market_sentiment", "Cautiously Positive"),
                "sentiment_score": sent_summary.get("sentiment_score", 0.28),
                "confidence": sent_summary.get("confidence", 0.78),
                "market_risk_level": "Medium",
                "positive_factors": sent_summary.get("top_positive_themes", ["Resilient domestic macro indicators"]),
                "negative_factors": sent_summary.get("top_negative_themes", ["Global rate volatility"]),
                "major_risks": sent_summary.get("major_risks", []),
                "important_news": analyzed[:5],
                "investment_context": [
                    "Market Regime is classified as 'Cautiously Bullish'.",
                    "Strategic asset allocations are designed for long-term compounding and should not be modified due to short-term news sentiment.",
                    "Systematic Investment Plans (SIPs) remain the most robust approach through market cycles.",
                ],
                "economic_indicators": {
                    "cpi_inflation": {"value": 4.85, "unit": "%", "status": "Moderate"},
                    "gdp_growth": {"value": 7.20, "unit": "%", "status": "Strong"},
                    "rbi_repo_rate": {"value": 6.50, "unit": "%", "status": "Stable"},
                },
                "market_indices": [
                    {"name": "Nifty 50", "value": 24820.50, "change_pct": 0.58},
                    {"name": "BSE Sensex", "value": 81380.20, "change_pct": 0.51},
                ],
                "asset_class_sentiment": sentiment_analyzer.compute_asset_class_sentiment(analyzed),
                "sector_sentiment": sec_summary,
                "is_live": True,
                "generated_at": datetime.now(timezone.utc).isoformat(),
            }
            market_cache.set(cache_key, result, 600)
            return result
        except Exception:
            return {
                "market_regime": "Neutral",
                "overall_sentiment": "Neutral",
                "sentiment_score": 0.0,
                "confidence": 0.70,
                "market_risk_level": "Medium",
                "positive_factors": ["Long-term domestic economic growth"],
                "negative_factors": ["Short-term market volatility"],
                "major_risks": ["Intermittent macroeconomic adjustments"],
                "important_news": [],
                "investment_context": ["Live market context is temporarily unavailable. Your core financial plan remains available."],
                "economic_indicators": {},
                "market_indices": [],
                "asset_class_sentiment": {},
                "sector_sentiment": [],
                "is_live": False,
                "generated_at": datetime.now(timezone.utc).isoformat(),
            }

    def generate_tactical_insights(
        self,
        market_context: Dict[str, Any],
        strategic_allocation: Dict[str, Any],
        risk_tolerance: str = "moderate",
    ) -> List[Dict[str, Any]]:
        """
        Generates tactical insights and prudent pacing recommendations
        without altering fundamental strategic asset allocations.
        """
        regime = market_context.get("market_regime", "Neutral")
        risk_level = market_context.get("market_risk_level", "Medium")
        sentiment_score = market_context.get("sentiment_score", 0.0)

        insights = []

        # 1. Pacing & Systematic Discipline
        if regime in ("High Volatility", "Cautiously Bearish", "Strong Bullish"):
            insights.append({
                "type": "execution_discipline",
                "title": "Systematic Investing Approach",
                "recommendation": (
                    f"Current market conditions indicate {regime.lower()} conditions (Risk Level: {risk_level}). "
                    f"Instead of deploying large lump-sum amounts, continue adhering to your planned systematic investment "
                    f"(SIP / phased) approach to benefit from rupee-cost averaging across market cycles."
                ),
            })
        else:
            insights.append({
                "type": "execution_discipline",
                "title": "Steady Compounding Discipline",
                "recommendation": (
                    f"Current market sentiment is {market_context.get('overall_sentiment', 'Positive').lower()}. "
                    f"Maintain regular monthly contributions in line with your strategic asset allocation targets."
                ),
            })

        # 2. Fixed Income & Debt Insights
        indicators = market_context.get("economic_indicators", {})
        repo_rate = indicators.get("rbi_repo_rate", {}).get("value", 6.5)
        cpi = indicators.get("cpi_inflation", {}).get("value", 4.85)
        real_yield = round(repo_rate - cpi, 2)

        insights.append({
            "type": "fixed_income_context",
            "title": "Fixed Income & Debt Context",
            "recommendation": (
                f"With the RBI policy rate at {repo_rate}% and inflation at {cpi}%, domestic real yields stand at "
                f"approximately {real_yield}%. Your recommended debt allocation provides crucial stability and predictable yield."
            ),
        })

        # 3. Gold & Multi-Asset Balance
        insights.append({
            "type": "portfolio_resilience",
            "title": "Multi-Asset Risk Shield",
            "recommendation": (
                "Market news reflects ongoing global macroeconomic movements. Your diversified portfolio structure "
                "(Equity, Debt, and Gold) is specifically designed to absorb sector fluctuations without jeopardizing your goals."
            ),
        })

        # 4. Anti-Panic Rule Reminder
        insights.append({
            "type": "anti_panic_principle",
            "title": "Strategic vs. Tactical Principle",
            "recommendation": (
                "Never initiate emotional buying or panic selling based on short-term headlines. "
                "Your core financial plan remains firmly rooted in your time horizon, financial goals, and risk profile."
            ),
        })

        return insights


market_context_engine = MarketContextEngine()
