"""
metrics.py

FastAPI router for Model Accuracy, Hit Rates, Performance History,
Manual Evaluation Trigger, and User Feedback Submission.
"""

from fastapi import APIRouter, Depends, Query, HTTPException, Body
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional

from app.database.session import get_db
from app.core.security import get_optional_current_user
from app.models.user import User
from app.services.metrics_service import (
    load_metrics_file,
    metrics_service,
    validate_ai_explanation,
)

router = APIRouter(prefix="/api/model-metrics", tags=["Model Accuracy & Metrics"])


class FeedbackRequest(BaseModel):
    feedback_type: str = Field(..., description="ai_explanation, suitability_match, stock_ranking")
    rating: int = Field(5, ge=1, le=5)
    is_helpful: bool = True
    comment: str = ""
    target_id: Optional[str] = None


@router.get("/summary")
async def get_model_metrics_summary(db: Session = Depends(get_db)):
    """
    Returns the comprehensive, ground-truth performance metrics for all 5 analytical models,
    including sample sizes, evaluation horizons, and last evaluation timestamps.
    """
    metrics_data = load_metrics_file()
    return metrics_data


@router.get("/history")
async def get_model_metrics_history(
    model_name: Optional[str] = Query(None, description="Optional filter by model key"),
):
    """
    Returns chronological historical evaluation snapshots for charting accuracy / hit rates over time.
    """
    metrics_data = load_metrics_file()
    models = metrics_data.get("models", {})

    if model_name and model_name in models:
        return {
            "model_name": model_name,
            "history": models[model_name].get("history", []),
        }

    history_map = {m_key: m_val.get("history", []) for m_key, m_val in models.items()}
    return {"history": history_map}


@router.post("/evaluate")
async def trigger_prediction_evaluation(db: Session = Depends(get_db)):
    """
    Evaluates all predictions whose time horizon has completed, updates database records,
    and recalculates the central model_metrics.json file.
    """
    result = metrics_service.evaluate_mature_predictions(db)
    return result


@router.post("/feedback")
async def submit_user_feedback(
    feedback: FeedbackRequest,
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    """
    Submits user validation feedback for AI explanation quality or suitability matches.
    """
    fb = metrics_service.record_user_feedback(
        db=db,
        feedback_type=feedback.feedback_type,
        rating=feedback.rating,
        is_helpful=feedback.is_helpful,
        comment=feedback.comment,
        target_id=feedback.target_id,
        user_id=current_user.id if current_user else None,
    )
    return {
        "status": "success",
        "feedback_id": fb.id,
        "message": "Feedback recorded successfully for model validation.",
    }
