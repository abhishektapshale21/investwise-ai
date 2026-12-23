import pytest
from app.services.market_intelligence.sentiment_analyzer import sentiment_analyzer


def test_positive_sentiment_scoring():
    res = sentiment_analyzer.analyze_article_text(
        headline="Nifty Surges to Record Highs as Domestic Inflows Rally",
        summary="Robust corporate earnings beat estimates and fuel strong investor enthusiasm across markets.",
    )
    assert res["sentiment_score"] > 0.15
    assert res["sentiment_label"] in ("Positive", "Very Positive")
    assert res["discrete_score"] in (0.5, 1.0)


def test_negative_sentiment_scoring():
    res = sentiment_analyzer.analyze_article_text(
        headline="Markets Slump as Inflation Risk and Geopolitical Tensions Rise",
        summary="Sharp selloff and severe losses hit equity indices due to recession and rate hike fears.",
    )
    assert res["sentiment_score"] < -0.15
    assert res["sentiment_label"] in ("Negative", "Very Negative")
    assert res["discrete_score"] in (-0.5, -1.0)


def test_neutral_sentiment_scoring():
    res = sentiment_analyzer.analyze_article_text(
        headline="Indices Trade in Narrow Range Ahead of Monthly Expiry",
        summary="Trading volume remained regular with benchmark indices closing virtually unchanged.",
    )
    assert -0.20 <= res["sentiment_score"] <= 0.20
    assert res["sentiment_label"] == "Neutral"


def test_sentiment_caching_by_hash():
    h = "Unique Test Headline 12345"
    s = "Unique Summary 12345"
    res1 = sentiment_analyzer.analyze_article_text(h, s)
    res2 = sentiment_analyzer.analyze_article_text(h, s)
    assert res1["article_hash"] == res2["article_hash"]
    assert res1 is res2  # cached reference


def test_aggregate_market_sentiment():
    sample_articles = [
        {
            "headline": "India GDP Growth Strong at 7.2%",
            "category": "Economy",
            "sentiment_score": 0.45,
            "importance_score": 85,
            "confidence": 0.85,
            "impact_level": "Critical",
        },
        {
            "headline": "Banking Net NPAs at Multi-Decade Low",
            "category": "Sector",
            "sentiment_score": 0.50,
            "importance_score": 80,
            "confidence": 0.82,
            "impact_level": "High",
        },
        {
            "headline": "Global Rate Uncertainty Causes Mild Headwinds",
            "category": "Global Events",
            "sentiment_score": -0.25,
            "importance_score": 70,
            "confidence": 0.75,
            "impact_level": "Medium",
        },
    ]

    agg = sentiment_analyzer.aggregate_market_sentiment(sample_articles)
    assert agg["sentiment_score"] > 0
    assert agg["overall_market_sentiment"] in ("Cautiously Positive", "Strong Bullish", "Bullish")
    assert len(agg["top_positive_themes"]) > 0
