"""
test_ai_explanation_validator.py

Unit tests for AI explanation numerical consistency validator and guardrails.
"""

from app.services.metrics_service import validate_ai_explanation


def test_valid_explanation():
    valid_text = (
        "Based on your age of 30 and moderate risk tolerance, we recommend maintaining a 60% equity "
        "and 40% debt asset allocation. Systematic SIPs help reduce volatility through rupee-cost averaging."
    )
    result = validate_ai_explanation(valid_text)
    assert result["is_valid"] is True
    assert result["unsupported_claims_count"] == 0


def test_disallowed_guarantee_phrase():
    invalid_text = "Invest in this equity fund because it provides a 100% safe, guaranteed return with zero risk."
    result = validate_ai_explanation(invalid_text)
    assert result["is_valid"] is False
    assert len(result["violations"]) >= 1
