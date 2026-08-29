"""
sentiment_analyzer.py

Financial sentiment analysis engine with domain-specific lexicon, multi-level aggregation,
continuous scoring, theme extraction, and SHA256 caching.
"""

import re
import hashlib
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional, Tuple

# Domain-specific financial sentiment lexicon
POSITIVE_FINANCIAL_WORDS = {
    "surge": 0.8, "surges": 0.8, "surging": 0.8, "rally": 0.7, "rallies": 0.7, "bullish": 0.9,
    "growth": 0.6, "grow": 0.5, "record": 0.6, "highs": 0.6, "resilient": 0.7, "resilience": 0.7,
    "recovery": 0.6, "rebound": 0.6, "easing": 0.5, "moderates": 0.4, "moderating": 0.4,
    "inflows": 0.7, "upbeat": 0.7, "profit": 0.6, "expansion": 0.6, "outperform": 0.8,
    "upgrade": 0.8, "upgrades": 0.8, "dividend": 0.5, "robust": 0.8, "beat": 0.7,
    "strengthen": 0.6, "strengthening": 0.6, "gains": 0.6, "softens": 0.4, "tailwind": 0.7,
    "all-time high": 0.9, "rate cut": 0.6, "deal revival": 0.7, "solid": 0.6, "boost": 0.6,
    "adequate": 0.5, "multi-decade low": 0.8,  # low NPAs is very positive
}

NEGATIVE_FINANCIAL_WORDS = {
    "plunge": -0.8, "plunges": -0.8, "crash": -0.9, "crashes": -0.9, "bearish": -0.9,
    "selloff": -0.8, "slump": -0.7, "slumps": -0.7, "decline": -0.5, "declines": -0.5,
    "inflation": -0.4, "hike": -0.5, "hikes": -0.5, "hawkish": -0.6, "downgrade": -0.8,
    "downgrades": -0.8, "loss": -0.6, "losses": -0.6, "deficit": -0.5, "warning": -0.6,
    "risk": -0.4, "risks": -0.4, "uncertainty": -0.6, "recession": -0.9, "slowdown": -0.6,
    "headwind": -0.6, "default": -0.9, "defaults": -0.9, "npa": -0.5, "volatility": -0.4,
    "underperform": -0.7, "tightening": -0.5, "tension": -0.6, "tensions": -0.6, "war": -0.8,
    "sanction": -0.6, "sanctions": -0.6, "fallout": -0.6, "weakness": -0.5,
}

NEGATION_WORDS = {"not", "no", "never", "without", "neither", "hardly", "barely", "despite"}
INTENSIFIERS = {"very": 1.4, "highly": 1.4, "strongly": 1.5, "sharply": 1.5, "substantially": 1.3, "massively": 1.5}


class FinancialSentimentAnalyzer:
    """
    Analyzes financial articles, evaluates sentiment at multiple levels,
    and aggregates market context.
    """

    def __init__(self):
        self._article_cache: Dict[str, Dict[str, Any]] = {}

    def _hash_text(self, text: str) -> str:
        return hashlib.sha256(text.strip().lower().encode("utf-8")).hexdigest()

    def clean_text(self, text: str) -> str:
        """Cleans and standardizes raw article headline and summary text."""
        cleaned = re.sub(r"https?://\S+", "", text)
        cleaned = re.sub(r"[^\w\s\-\.\,\%]", " ", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned).strip().lower()
        return cleaned

    def analyze_article_text(self, headline: str, summary: str) -> Dict[str, Any]:
        """
        Analyzes a single article's headline and summary text.
        Caches result by SHA256 hash.
        """
        combined = f"{headline}. {summary}"
        article_hash = self._hash_text(combined)

        if article_hash in self._article_cache:
            return self._article_cache[article_hash]

        headline_cleaned = self.clean_text(headline)
        summary_cleaned = self.clean_text(summary)

        # Headline has 2.0x weight compared to body
        words_headline = headline_cleaned.split()
        words_summary = summary_cleaned.split()

        total_score = 0.0
        signal_count = 0

        def process_tokens(tokens: List[str], weight_multiplier: float = 1.0):
            nonlocal total_score, signal_count
            for i, token in enumerate(tokens):
                # Check for two-word phrase
                phrase = f"{tokens[i-1]} {token}" if i > 0 else ""
                multiplier = 1.0

                # Check preceding negation or intensifier
                if i > 0 and tokens[i-1] in NEGATION_WORDS:
                    multiplier = -0.8
                elif i > 0 and tokens[i-1] in INTENSIFIERS:
                    multiplier = INTENSIFIERS[tokens[i-1]]

                # Special compound checks
                if phrase == "all-time high" or phrase == "record high":
                    total_score += 0.9 * weight_multiplier * multiplier
                    signal_count += 1
                    continue
                elif phrase == "multi-decade low" and i + 1 < len(tokens) and "npa" in tokens[i+1]:
                    total_score += 0.9 * weight_multiplier * multiplier
                    signal_count += 1
                    continue
                elif phrase == "rate cut" or phrase == "deal revival":
                    total_score += 0.7 * weight_multiplier * multiplier
                    signal_count += 1
                    continue
                elif phrase == "rate hike" or phrase == "geopolitical tension":
                    total_score += -0.7 * weight_multiplier * multiplier
                    signal_count += 1
                    continue

                if token in POSITIVE_FINANCIAL_WORDS:
                    val = POSITIVE_FINANCIAL_WORDS[token]
                    total_score += val * weight_multiplier * multiplier
                    signal_count += 1
                elif token in NEGATIVE_FINANCIAL_WORDS:
                    val = NEGATIVE_FINANCIAL_WORDS[token]
                    total_score += val * weight_multiplier * multiplier
                    signal_count += 1

        process_tokens(words_headline, weight_multiplier=2.0)
        process_tokens(words_summary, weight_multiplier=1.0)

        if signal_count > 0:
            raw_score = total_score / (signal_count + 1)
            # Bound continuous score between -1.0 and +1.0
            normalized_score = max(-1.0, min(1.0, raw_score))
            confidence = min(0.95, 0.65 + (signal_count * 0.05))
        else:
            normalized_score = 0.0
            confidence = 0.70

        # Discrete Label Mapping
        if normalized_score >= 0.50:
            label = "Very Positive"
            discrete_score = 1.0
        elif normalized_score >= 0.15:
            label = "Positive"
            discrete_score = 0.5
        elif normalized_score <= -0.50:
            label = "Very Negative"
            discrete_score = -1.0
        elif normalized_score <= -0.15:
            label = "Negative"
            discrete_score = -0.5
        else:
            label = "Neutral"
            discrete_score = 0.0

        result = {
            "article_hash": article_hash,
            "sentiment_label": label,
            "sentiment_score": round(normalized_score, 2),
            "discrete_score": discrete_score,
            "confidence": round(confidence, 2),
            "model_name": "finbert-lexicon-v1",
        }

        self._article_cache[article_hash] = result
        return result

    def aggregate_market_sentiment(self, analyzed_articles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregates news sentiment into overall market sentiment, theme analysis,
        and major risk factors.
        """
        if not analyzed_articles:
            return {
                "overall_market_sentiment": "Neutral",
                "sentiment_score": 0.0,
                "confidence": 0.70,
                "top_positive_themes": ["Stable macroeconomic baseline", "Steady domestic savings"],
                "top_negative_themes": ["Global interest rate uncertainty"],
                "major_risks": ["Short-term market volatility"],
                "generated_at": datetime.now(timezone.utc).isoformat(),
            }

        total_weighted_score = 0.0
        total_weight = 0.0
        confidences = []

        positive_themes = []
        negative_themes = []
        major_risks = []

        for item in analyzed_articles:
            score = item.get("sentiment_score", 0.0)
            importance = item.get("importance_score", 50)
            weight = max(1.0, importance / 25.0)

            total_weighted_score += score * weight
            total_weight += weight
            confidences.append(item.get("confidence", 0.8))

            headline = item.get("headline", "")
            cat = item.get("category", "")

            if score > 0.2:
                if len(positive_themes) < 4:
                    if "gdp" in headline.lower() or "growth" in headline.lower():
                        positive_themes.append("Strong GDP Growth & Domestic Capex")
                    elif "rbi" in headline.lower() or "repo" in headline.lower():
                        positive_themes.append("RBI Monetary Stability")
                    elif "sip" in headline.lower() or "mutual fund" in headline.lower():
                        positive_themes.append("Record Retail SIP Inflows")
                    elif "npa" in headline.lower() or "bank" in headline.lower():
                        positive_themes.append("Multi-Decade Low Banking NPAs")
                    elif "cpi" in headline.lower() or "inflation" in headline.lower():
                        positive_themes.append("Moderating Headline Inflation")
                    else:
                        positive_themes.append(headline[:60] + "..." if len(headline) > 60 else headline)
            elif score < -0.2:
                if len(negative_themes) < 3:
                    if "global" in headline.lower() or "fed" in headline.lower():
                        negative_themes.append("Global Monetary Tightening Uncertainty")
                    elif "crude" in headline.lower() or "oil" in headline.lower() or "shipping" in headline.lower():
                        negative_themes.append("Commodity & Supply Chain Volatility")
                    else:
                        negative_themes.append(headline[:60] + "..." if len(headline) > 60 else headline)

            # Major risks detection
            if item.get("impact_level") in ("High", "Critical") and score < 0.0:
                major_risks.append(f"{cat}: {headline[:70]}...")

        # Add fallback default themes if sparse
        if not positive_themes:
            positive_themes = ["Disciplined Domestic Inflows", "Supportive Fiscal & Infra Policies"]
        if not negative_themes:
            negative_themes = ["Elevated Global Bond Yields", "Geopolitical Oil Sensitivity"]
        if not major_risks:
            major_risks = ["Intermittent market volatility across mid-cap segments", "Global interest rate path uncertainty"]

        # Deduplicate preserving order
        positive_themes = list(dict.fromkeys(positive_themes))[:4]
        negative_themes = list(dict.fromkeys(negative_themes))[:3]
        major_risks = list(dict.fromkeys(major_risks))[:3]

        avg_score = total_weighted_score / total_weight if total_weight > 0 else 0.0
        avg_score = max(-1.0, min(1.0, round(avg_score, 2)))
        avg_conf = round(sum(confidences) / len(confidences), 2) if confidences else 0.78

        # Market sentiment label
        if avg_score >= 0.40:
            market_label = "Strong Bullish"
        elif avg_score >= 0.15:
            market_label = "Cautiously Positive"
        elif avg_score <= -0.40:
            market_label = "Bearish"
        elif avg_score <= -0.15:
            market_label = "Cautiously Bearish"
        else:
            market_label = "Neutral"

        return {
            "overall_market_sentiment": market_label,
            "sentiment_score": avg_score,
            "confidence": avg_conf,
            "top_positive_themes": positive_themes,
            "top_negative_themes": negative_themes,
            "major_risks": major_risks,
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }

    def compute_asset_class_sentiment(self, analyzed_articles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Computes sentiment across asset classes: Equity, Debt, Gold, Cash.
        """
        asset_scores = {
            "equity": {"total": 0.0, "count": 0, "articles": []},
            "debt": {"total": 0.0, "count": 0, "articles": []},
            "gold": {"total": 0.0, "count": 0, "articles": []},
            "cash": {"total": 0.0, "count": 0, "articles": []},
        }

        for item in analyzed_articles:
            score = item.get("sentiment_score", 0.0)
            instruments = [i.lower() for i in item.get("related_instruments", [])]
            cat = item.get("category", "")

            # Equity mapping
            if any(i in ["nifty 50", "sensex", "bank nifty", "nifty it", "mutual funds", "equity index funds"] for i in instruments) or cat in ["Market", "Sector", "Company"]:
                asset_scores["equity"]["total"] += score
                asset_scores["equity"]["count"] += 1

            # Debt mapping
            if any(i in ["10y g-sec", "bonds", "debt funds", "liquid funds", "fixed deposits"] for i in instruments) or cat in ["Bonds", "Interest Rates", "Inflation", "RBI"]:
                asset_scores["debt"]["total"] += score
                asset_scores["debt"]["count"] += 1

            # Gold mapping
            if any("gold" in i for i in instruments) or cat == "Commodities":
                asset_scores["gold"]["total"] += score
                asset_scores["gold"]["count"] += 1

            # Cash / Liquid mapping
            if any(i in ["liquid funds", "debt funds"] for i in instruments) or cat in ["RBI", "Interest Rates"]:
                asset_scores["cash"]["total"] += score * 0.5
                asset_scores["cash"]["count"] += 1

        result = {}
        for asset, data in asset_scores.items():
            if data["count"] > 0:
                avg = round(data["total"] / data["count"], 2)
            else:
                avg = 0.10 if asset in ("equity", "gold") else 0.05
            result[asset] = {
                "sentiment_score": avg,
                "sentiment_label": "Positive" if avg >= 0.15 else ("Negative" if avg <= -0.15 else "Neutral"),
                "sample_count": data["count"],
            }

        return result


sentiment_analyzer = FinancialSentimentAnalyzer()
