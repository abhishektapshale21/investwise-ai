"""
test_market_analyzer_api.py

Integration tests for Stock Analyzer, Mutual Fund Analyzer, and Market Analyzer endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_get_stocks_top_5():
    response = client.get("/api/stocks/top-5?period=1m&limit=5")
    assert response.status_code == 200
    data = response.json()
    assert "rankings" in data
    assert len(data["rankings"]) <= 5
    assert data["period"] == "1m"
    if data["rankings"]:
        first = data["rankings"][0]
        assert "symbol" in first
        assert "rank" in first
        assert "why_ranked" in first
        assert "overall_performance_score" in first


def test_get_stock_analysis():
    response = client.get("/api/stocks/RELIANCE/analysis")
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == "RELIANCE"
    assert "fundamentals" in data
    assert "technicals" in data
    assert "risk_metrics" in data


def test_get_stock_history():
    response = client.get("/api/stocks/TCS/history?days=30")
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == "TCS"
    assert len(data["history"]) > 0


def test_get_stock_news():
    response = client.get("/api/stocks/INFY/news")
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == "INFY"
    assert "articles" in data


def test_get_stock_sectors():
    response = client.get("/api/stocks/sectors")
    assert response.status_code == 200
    data = response.json()
    assert "sectors" in data
    assert len(data["sectors"]) > 0


def test_get_mutual_funds_top_5():
    response = client.get("/api/mutual-funds/top-5?period=overall&limit=5")
    assert response.status_code == 200
    data = response.json()
    assert "rankings" in data
    assert len(data["rankings"]) <= 5
    if data["rankings"]:
        first = data["rankings"][0]
        assert "scheme_name" in first
        assert "consistency_score" in first
        assert "why_ranked" in first


def test_compare_mutual_funds():
    response = client.get("/api/mutual-funds/compare?scheme_codes=120503,122639")
    assert response.status_code == 200
    data = response.json()
    assert "funds" in data
    assert len(data["funds"]) == 2


def test_market_analyzer_status_and_refresh():
    status_res = client.get("/api/market-analyzer/last-update")
    assert status_res.status_code == 200
    assert "last_updated" in status_res.json()

    refresh_res = client.post("/api/market-analyzer/refresh")
    assert refresh_res.status_code == 200
    assert refresh_res.json()["status"] == "success"


def test_personalized_suitability_matching():
    response = client.get("/api/market-analyzer/personalized")
    assert response.status_code == 200
    data = response.json()
    assert "market_top_performers" in data
    assert "suitable_opportunities_for_user" in data
    assert len(data["suitable_opportunities_for_user"]["stocks"]) > 0
    assert len(data["suitable_opportunities_for_user"]["mutual_funds"]) > 0
