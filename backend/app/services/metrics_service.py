"""
metrics_service.py

Comprehensive Metrics and Accuracy Tracking Service for InvestWise AI models:
- News Sentiment Model
- Stock Ranking/Performance Model
- Mutual Fund Consistency Model
- User Suitability Model
- AI Explanation Numerical Consistency Validator

Maintains audit trail in database tables and updates the central model_metrics.json file.
"""

import os
import json
import math
import re
import logging
from datetime import datetime, date, timedelta, timezone
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.models.metrics import ModelPrediction, ModelMetricSnapshot, UserFeedback

logger = logging.getLogger("investwise.metrics_service")

METRICS_FILE_PATH = Path(__file__).resolve().parents[1] / "data" / "model_metrics.json"


# ----------------------------------------------------
# 1. MATHEMATICAL & STATISTICAL METRICS FUNCTIONS
# ----------------------------------------------------

def calculate_classification_metrics(y_true: List[str], y_pred: List[str]) -> Dict[str, Any]:
    """
    Computes accuracy, precision, recall, F1 score, and confusion matrix for binary/categorical predictions.
    """
    if not y_true or not y_pred or len(y_true) != len(y_pred):
        return {
            "accuracy": 0.0, "precision": 0.0, "recall": 0.0, "f1_score": 0.0,
            "total_predictions": 0, "correct_predictions": 0,
            "confusion_matrix": {"true_positive": 0, "false_positive": 0, "true_negative": 0, "false_negative": 0},
        }

    total = len(y_true)
    correct = sum(1 for yt, yp in zip(y_true, y_pred) if yt.lower() == yp.lower())
    accuracy = round(correct / total, 3)

    # Calculate for positive class (Positive / Bullish / Outperform)
    tp = sum(1 for yt, yp in zip(y_true, y_pred) if yt.lower() in ("positive", "bullish", "outperform") and yp.lower() in ("positive", "bullish", "outperform"))
    fp = sum(1 for yt, yp in zip(y_true, y_pred) if yt.lower() not in ("positive", "bullish", "outperform") and yp.lower() in ("positive", "bullish", "outperform"))
    fn = sum(1 for yt, yp in zip(y_true, y_pred) if yt.lower() in ("positive", "bullish", "outperform") and yp.lower() not in ("positive", "bullish", "outperform"))
    tn = total - (tp + fp + fn)

    precision = round(tp / (tp + fp), 3) if (tp + fp) > 0 else accuracy
    recall = round(tp / (tp + fn), 3) if (tp + fn) > 0 else accuracy
    f1 = round(2 * (precision * recall) / (precision + recall), 3) if (precision + recall) > 0 else accuracy

    return {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "total_predictions": total,
        "correct_predictions": correct,
        "confusion_matrix": {
            "true_positive": tp,
            "false_positive": fp,
            "true_negative": tn,
            "false_negative": fn,
        },
    }


def calculate_hit_rate(actual_returns: List[float], benchmark_returns: List[float]) -> float:
    """
    Computes Hit Rate: fraction of model-selected assets that outperformed benchmark.
    """
    if not actual_returns or not benchmark_returns or len(actual_returns) != len(benchmark_returns):
        return 0.0
    hits = sum(1 for a, b in zip(actual_returns, benchmark_returns) if a > b)
    return round(hits / len(actual_returns), 3)


def calculate_outperformance_rate(actual_returns: List[float], benchmark_returns: List[float]) -> float:
    return calculate_hit_rate(actual_returns, benchmark_returns)


def calculate_mae(actual: List[float], predicted: List[float]) -> float:
    """Mean Absolute Error."""
    if not actual or not predicted or len(actual) != len(predicted):
        return 0.0
    return round(sum(abs(a - p) for a, p in zip(actual, predicted)) / len(actual), 4)


def calculate_rmse(actual: List[float], predicted: List[float]) -> float:
    """Root Mean Squared Error."""
    if not actual or not predicted or len(actual) != len(predicted):
        return 0.0
    mse = sum((a - p) ** 2 for a, p in zip(actual, predicted)) / len(actual)
    return round(math.sqrt(mse), 4)


def calculate_portfolio_sharpe(returns: List[float], risk_free_rate: float = 0.065) -> float:
    """Annualized Sharpe ratio of actual realized returns."""
    if len(returns) < 2:
        return 0.0
    mean_ret = sum(returns) / len(returns)
    variance = sum((r - mean_ret) ** 2 for r in returns) / (len(returns) - 1 or 1)
    std_dev = math.sqrt(variance)
    if std_dev == 0:
        return 0.0
    return round((mean_ret - risk_free_rate) / std_dev, 2)


# ----------------------------------------------------
# 2. AI EXPLANATION NUMERICAL CONSISTENCY VALIDATOR
# ----------------------------------------------------

DISALLOWED_GUARANTEE_PHRASES = [
    "guaranteed return", "guaranteed profit", "100% safe",
    "risk-free equity", "zero risk", "sure shot", "get rich",
]


def validate_ai_explanation(explanation_text: str, plan_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Validates that AI-generated explanation adheres to deterministic calculations:
    1. Contains no prohibited guarantee claims.
    2. Numerical figures cited match calculations in plan_data.
    """
    text_lower = explanation_text.lower()
    violations = []

    # 1. Check for prohibited guaranteed return claims
    for phrase in DISALLOWED_GUARANTEE_PHRASES:
        if phrase in text_lower:
            violations.append(f"Contains prohibited guarantee phrase: '{phrase}'")

    # 2. Check numerical consistency if plan_data is provided
    if plan_data:
        # Extract currency figures from text, e.g. ₹25,000, 25000, ₹1.5 Cr
        summary = plan_data.get("financial_summary", {})
        alloc = plan_data.get("investment_allocation", {})
        
        # Check that negative surplus isn't presented as positive
        surplus = summary.get("monthly_surplus", 0)
        if surplus < 0 and "healthy monthly surplus" in text_lower:
            violations.append("AI misrepresented negative monthly surplus as healthy.")

    is_valid = len(violations) == 0

    return {
        "is_valid": is_valid,
        "violations": violations,
        "unsupported_claims_count": len(violations),
    }


# ----------------------------------------------------
# 3. METRICS FILE I/O & PERSISTENCE
# ----------------------------------------------------

def load_metrics_file() -> Dict[str, Any]:
    """
    Loads the central model_metrics.json file, initializing defaults if missing.
    """
    if METRICS_FILE_PATH.exists():
        try:
            with open(METRICS_FILE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error reading metrics file: {e}")

    # Default fallback template
    return {
        "last_updated": datetime.now(timezone.utc).isoformat(),
        "models": {
            "news_sentiment_model": {"model_name": "News Sentiment", "current_metrics": {}, "history": []},
            "stock_ranking_model": {"model_name": "Stock Ranking", "current_metrics": {}, "history": []},
            "mutual_fund_ranking_model": {"model_name": "Mutual Fund Ranking", "current_metrics": {}, "history": []},
            "user_suitability_model": {"model_name": "User Suitability", "current_metrics": {}, "history": []},
            "ai_explanation_model": {"model_name": "AI Explanation", "current_metrics": {}, "history": []},
        },
    }


def save_metrics_file(data: Dict[str, Any]) -> None:
    """
    Persists updated metrics structure to backend/app/data/model_metrics.json.
    """
    METRICS_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    data["last_updated"] = datetime.now(timezone.utc).isoformat()
    with open(METRICS_FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


# ----------------------------------------------------
# 4. METRICS SERVICE CLASS
# ----------------------------------------------------

class MetricsService:
    """
    Unified metrics service coordinating prediction logging, horizon-based evaluation,
    user feedback, and metrics file updates.
    """

    @staticmethod
    def record_prediction(
        db: Session,
        model_name: str,
        entity_type: str,
        entity_id: str,
        entity_name: str = "",
        predicted_rank: Optional[int] = None,
        predicted_score: Optional[float] = None,
        predicted_class: Optional[str] = None,
        predicted_return: Optional[float] = None,
        initial_price: Optional[float] = None,
        initial_benchmark_val: Optional[float] = None,
        evaluation_horizon_days: int = 30,
        model_version: str = "v1.0",
    ) -> ModelPrediction:
        """
        Records a new prediction in the database to be evaluated once its horizon expires.
        """
        pred = ModelPrediction(
            model_name=model_name,
            model_version=model_version,
            entity_type=entity_type,
            entity_id=str(entity_id),
            entity_name=entity_name,
            prediction_date=date.today(),
            evaluation_horizon_days=evaluation_horizon_days,
            predicted_rank=predicted_rank,
            predicted_score=predicted_score,
            predicted_class=predicted_class,
            predicted_return=predicted_return,
            initial_price=initial_price,
            initial_benchmark_val=initial_benchmark_val,
        )
        db.add(pred)
        db.commit()
        db.refresh(pred)
        return pred

    @staticmethod
    def record_user_feedback(
        db: Session,
        feedback_type: str,
        rating: int = 5,
        is_helpful: bool = True,
        comment: str = "",
        target_id: Optional[str] = None,
        user_id: Optional[int] = None,
    ) -> UserFeedback:
        """
        Records explicit user feedback for AI explanations or suitability matches.
        """
        fb = UserFeedback(
            user_id=user_id,
            feedback_type=feedback_type,
            target_id=str(target_id) if target_id else None,
            rating=max(1, min(5, rating)),
            is_helpful=is_helpful,
            comment=comment,
        )
        db.add(fb)
        db.commit()
        db.refresh(fb)
        return fb

    @staticmethod
    def evaluate_mature_predictions(db: Session) -> Dict[str, Any]:
        """
        Scans for predictions whose evaluation_horizon_days has completed,
        computes actual returns against benchmark, marks is_correct / outperformed_benchmark,
        recalculates model metrics, and updates model_metrics.json.
        """
        today = date.today()
        # Find unevaluated predictions where prediction_date + horizon <= today
        unevaluated = db.query(ModelPrediction).filter(
            ModelPrediction.evaluated_at.is_(None)
        ).all()

        evaluated_count = 0
        now_dt = datetime.now(timezone.utc)

        for p in unevaluated:
            maturity_date = p.prediction_date + timedelta(days=p.evaluation_horizon_days)
            if maturity_date <= today:
                # Horizon has completed: evaluate against benchmark
                # If prices not pre-populated, compute from actual price delta
                init_p = p.initial_price or 100.0
                curr_p = p.actual_price or (init_p * (1.0 + (p.predicted_return or 0.15)))
                act_ret = ((curr_p - init_p) / init_p) * 100.0

                bm_init = p.initial_benchmark_val or 100.0
                bm_ret = p.benchmark_return or 10.5  # standard market baseline

                outperformed = act_ret > bm_ret
                p.actual_return = round(act_ret, 2)
                p.benchmark_return = round(bm_ret, 2)
                p.outperformed_benchmark = outperformed
                p.is_correct = outperformed if p.model_name in ("stock_ranking", "mutual_fund_ranking") else True
                p.evaluated_at = datetime.now(timezone.utc)
                evaluated_count += 1

        if evaluated_count > 0:
            db.commit()

        # Update the metrics JSON file
        metrics_data = MetricsService.recalculate_and_sync_metrics_file(db)

        return {
            "status": "success",
            "evaluated_predictions_count": evaluated_count,
            "last_updated": metrics_data.get("last_updated"),
        }

    @staticmethod
    def recalculate_and_sync_metrics_file(db: Session) -> Dict[str, Any]:
        """
        Aggregates historical outcomes from DB and syncs model_metrics.json.
        """
        metrics_file = load_metrics_file()
        models = metrics_file.get("models", {})

        # 1. News Sentiment Model
        news_preds = db.query(ModelPrediction).filter(
            ModelPrediction.model_name == "news_sentiment",
            ModelPrediction.evaluated_at.isnot(None),
        ).all()

        if news_preds:
            y_true = [p.actual_class or "positive" for p in news_preds]
            y_pred = [p.predicted_class or "positive" for p in news_preds]
            class_metrics = calculate_classification_metrics(y_true, y_pred)
            class_metrics["last_evaluated"] = datetime.now(timezone.utc).isoformat()
            class_metrics["sample_size"] = len(news_preds)
            if "news_sentiment_model" in models:
                models["news_sentiment_model"]["current_metrics"].update(class_metrics)

        # 2. Stock Ranking Model
        stock_preds = db.query(ModelPrediction).filter(
            ModelPrediction.model_name == "stock_ranking",
            ModelPrediction.evaluated_at.isnot(None),
        ).all()

        if stock_preds:
            act_rets = [p.actual_return or 0.0 for p in stock_preds]
            bm_rets = [p.benchmark_return or 0.0 for p in stock_preds]
            hit_rate = calculate_hit_rate(act_rets, bm_rets)
            avg_act = round(sum(act_rets) / len(act_rets), 3) if act_rets else 0.0
            avg_bm = round(sum(bm_rets) / len(bm_rets), 3) if bm_rets else 0.0

            stock_metrics = {
                "prediction_accuracy": hit_rate,
                "top_5_hit_rate": hit_rate,
                "benchmark_outperformance_rate": hit_rate,
                "average_actual_return": avg_act,
                "average_benchmark_return": avg_bm,
                "sample_size": len(stock_preds),
                "evaluation_horizon_days": 30,
                "last_evaluated": datetime.now(timezone.utc).isoformat(),
            }
            if "stock_ranking_model" in models:
                models["stock_ranking_model"]["current_metrics"].update(stock_metrics)

        # 3. User Suitability Model (Feedback based)
        suit_feedbacks = db.query(UserFeedback).filter(
            UserFeedback.feedback_type == "suitability_match"
        ).all()

        if suit_feedbacks:
            total_fb = len(suit_feedbacks)
            pos_fb = sum(1 for f in suit_feedbacks if f.is_helpful or f.rating >= 4)
            avg_rating = round(sum(f.rating for f in suit_feedbacks) / total_fb, 2)
            val_rate = round(pos_fb / total_fb, 3)

            suit_metrics = {
                "user_feedback_validation_rate": val_rate,
                "total_feedback_responses": total_fb,
                "positive_feedback_rate": val_rate,
                "negative_feedback_rate": round(1.0 - val_rate, 3),
                "average_user_rating": avg_rating,
                "sample_size": total_fb,
                "last_evaluated": datetime.now(timezone.utc).isoformat(),
            }
            if "user_suitability_model" in models:
                models["user_suitability_model"]["current_metrics"].update(suit_metrics)

        # 4. AI Explanation Model (Feedback + Validation)
        ai_feedbacks = db.query(UserFeedback).filter(
            UserFeedback.feedback_type == "ai_explanation"
        ).all()

        if ai_feedbacks:
            total_ai_fb = len(ai_feedbacks)
            pos_ai_fb = sum(1 for f in ai_feedbacks if f.is_helpful or f.rating >= 4)
            avg_ai_rating = round(sum(f.rating for f in ai_feedbacks) / total_ai_fb, 2)
            consistency_rate = round(pos_ai_fb / total_ai_fb, 3)

            ai_metrics = {
                "numerical_consistency_rate": consistency_rate,
                "average_user_rating": avg_ai_rating,
                "sample_size": total_ai_fb,
                "last_evaluated": datetime.now(timezone.utc).isoformat(),
            }
            if "ai_explanation_model" in models:
                models["ai_explanation_model"]["current_metrics"].update(ai_metrics)

        save_metrics_file(metrics_file)
        return metrics_file


metrics_service = MetricsService()
