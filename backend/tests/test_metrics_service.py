"""
test_metrics_service.py

Unit tests for MetricsService prediction logging, horizon-based evaluation, and file syncing.
"""

from datetime import date, timedelta

from app.services.metrics_service import metrics_service, load_metrics_file


def test_record_prediction_and_evaluate():
    past_date = date.today() - timedelta(days=40)
    pred = metrics_service.record_prediction(
        model_name="stock_ranking",
        model_version="v1.0-test",
        entity_type="stock",
        entity_id="TESTSYM",
        entity_name="Test Stock Ltd",
        prediction_date=past_date,
        evaluation_horizon_days=30,
        predicted_rank=1,
        predicted_score=88.0,
        predicted_class="outperform",
        predicted_return=20.0,
        initial_price=100.0,
        actual_price=125.0,
        initial_benchmark_val=100.0,
        benchmark_return=12.0,
    )
    assert pred.id is not None

    eval_result = metrics_service.evaluate_mature_predictions()
    assert eval_result["status"] == "success"
    assert eval_result["evaluated_predictions_count"] >= 1

    m_file = load_metrics_file()
    assert "models" in m_file
    assert "stock_ranking_model" in m_file["models"]
    matched = [p for p in m_file.get("predictions", []) if p.get("id") == pred.id]
    assert matched and matched[0]["evaluated_at"] is not None
    assert matched[0]["outperformed_benchmark"] is True
    assert matched[0]["is_correct"] is True


def test_record_user_feedback():
    fb = metrics_service.record_user_feedback(
        feedback_type="ai_explanation",
        rating=5,
        is_helpful=True,
        comment="Clear and accurate explanation.",
        target_id="plan_101",
    )
    assert fb.id is not None
    assert fb.rating == 5
    assert fb.is_helpful is True
