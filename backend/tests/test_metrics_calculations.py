
import pytest
from app.services.metrics_service import (
    calculate_classification_metrics,
    calculate_hit_rate,
    calculate_outperformance_rate,
    calculate_mae,
    calculate_rmse,
    calculate_portfolio_sharpe,
)


def test_calculate_classification_metrics():
    y_true = ["positive", "positive", "negative", "negative", "positive"]
    y_pred = ["positive", "positive", "positive", "negative", "negative"]

    metrics = calculate_classification_metrics(y_true, y_pred)
    assert metrics["total_predictions"] == 5
    assert metrics["correct_predictions"] == 3
    assert metrics["accuracy"] == 0.6
    assert 0.0 <= metrics["precision"] <= 1.0
    assert 0.0 <= metrics["recall"] <= 1.0
    assert 0.0 <= metrics["f1_score"] <= 1.0
    assert "confusion_matrix" in metrics


def test_calculate_hit_rate():
    # 4 out of 5 outperformed benchmark
    actual_returns = [15.0, 22.0, 8.0, 19.0, 30.0]
    benchmark_returns = [10.0, 12.0, 10.0, 15.0, 20.0]

    hit_rate = calculate_hit_rate(actual_returns, benchmark_returns)
    assert hit_rate == 0.8
    assert calculate_outperformance_rate(actual_returns, benchmark_returns) == 0.8


def test_calculate_regression_errors():
    actual = [10.0, 20.0, 30.0]
    predicted = [12.0, 18.0, 32.0]

    mae = calculate_mae(actual, predicted)
    rmse = calculate_rmse(actual, predicted)

    assert mae == 2.0
    assert rmse == 2.0


def test_calculate_portfolio_sharpe():
    returns = [0.12, 0.18, 0.15, 0.22, 0.19]
    sharpe = calculate_portfolio_sharpe(returns, risk_free_rate=0.065)
    assert sharpe > 0.0
