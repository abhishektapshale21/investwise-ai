"""
test_metrics_api.py

Integration tests for Model Metrics API router endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_get_model_metrics_summary(client):
    response = client.get("/api/model-metrics/summary")
    assert response.status_code == 200
    data = response.json()
    assert "models" in data
    models = data["models"]
    assert "news_sentiment_model" in models
    assert "stock_ranking_model" in models
    assert "mutual_fund_ranking_model" in models
    assert "user_suitability_model" in models
    assert "ai_explanation_model" in models


def test_get_model_metrics_history(client):
    response = client.get("/api/model-metrics/history")
    assert response.status_code == 200
    data = response.json()
    assert "history" in data


def test_trigger_prediction_evaluation(client):
    response = client.post("/api/model-metrics/evaluate")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"


def test_submit_user_feedback(client):
    payload = {
        "feedback_type": "suitability_match",
        "rating": 5,
        "is_helpful": True,
        "comment": "Stock recommendations matched my risk appetite well.",
        "target_id": "RELIANCE",
    }
    response = client.post("/api/model-metrics/feedback", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "feedback_id" in data
