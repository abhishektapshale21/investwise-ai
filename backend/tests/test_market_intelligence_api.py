import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_market_overview_endpoint():
    response = client.get("/api/market-intelligence/overview")
    assert response.status_code == 200
    data = response.json()
    assert "market_regime" in data
    assert "overall_sentiment" in data
    assert "sentiment_score" in data
    assert "economic_indicators" in data
    assert "market_indices" in data


def test_market_news_feed_endpoint():
    response = client.get("/api/market-intelligence/news?limit=10")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "articles" in data
    assert len(data["articles"]) <= 10
    if data["articles"]:
        first = data["articles"][0]
        assert "headline" in first
        assert "sentiment" in first
        assert "importance_score" in first


def test_market_news_category_filter():
    response = client.get("/api/market-intelligence/news?category=RBI")
    assert response.status_code == 200
    data = response.json()
    for art in data["articles"]:
        assert art["category"] == "RBI"


def test_sector_sentiment_endpoint():
    response = client.get("/api/market-intelligence/sectors")
    assert response.status_code == 200
    data = response.json()
    assert "sectors" in data
    assert len(data["sectors"]) > 0
    first_sector = data["sectors"][0]
    assert "sector_name" in first_sector
    assert "sentiment_label" in first_sector
    assert "sentiment_score" in first_sector


def test_sentiment_history_endpoint():
    response = client.get("/api/market-intelligence/sentiment-history?limit=10")
    assert response.status_code == 200
    data = response.json()
    assert "history" in data
    assert len(data["history"]) <= 10


def test_market_refresh_endpoint():
    response = client.post("/api/market-intelligence/refresh")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "refreshed"
