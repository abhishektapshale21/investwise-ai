"""
test_metrics_service.py

Unit and database tests for MetricsService prediction logging, horizon-based evaluation, and file syncing.
"""

from datetime import date, timedelta
from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.services.metrics_service import metrics_service, load_metrics_file
from app.models.metrics import ModelPrediction, UserFeedback


def test_record_prediction_and_evaluate():
    db = SessionLocal()
    try:
        # Record a past prediction that is mature (prediction_date 40 days ago, horizon 30 days)
        past_date = date.today() - timedelta(days=40)
        pred = ModelPrediction(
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
        db.add(pred)
        db.commit()

        # Run mature evaluation
        eval_result = metrics_service.evaluate_mature_predictions(db)
        assert eval_result["status"] == "success"
        assert eval_result["evaluated_predictions_count"] >= 1

        db.refresh(pred)
        assert pred.evaluated_at is not None
        assert pred.outperformed_benchmark is True
        assert pred.is_correct is True

        # Verify metrics file was loaded and updated
        m_file = load_metrics_file()
        assert "models" in m_file
        assert "stock_ranking_model" in m_file["models"]
    finally:
        db.close()


def test_record_user_feedback():
    db = SessionLocal()
    try:
        fb = metrics_service.record_user_feedback(
            db=db,
            feedback_type="ai_explanation",
            rating=5,
            is_helpful=True,
            comment="Clear and accurate explanation.",
            target_id="plan_101",
        )
        assert fb.id is not None
        assert fb.rating == 5
        assert fb.is_helpful is True
    finally:
        db.close()
