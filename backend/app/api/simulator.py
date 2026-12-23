from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.plan import SimulatorRequest
from app.services.plan_builder import build_plan_inputs
from app.services.retirement_calculator import calculate_retirement_readiness

router = APIRouter(prefix="/api/simulator", tags=["simulator"])


@router.post("/calculate", response_model=None)
def simulate(
    payload: SimulatorRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        inputs = build_plan_inputs(db, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    monthly_income = payload.monthly_income if payload.monthly_income is not None else inputs["monthly_income"]
    retirement_age = payload.retirement_age if payload.retirement_age is not None else inputs["retirement_age"]
    inflation_rate = payload.inflation_rate if payload.inflation_rate is not None else 0.06

    total_emi = sum(d["emi_amount"] for d in inputs["debts"])
    essential = inputs["essential_expenses"]
    lifestyle = inputs["lifestyle_expenses"]
    baseline_surplus = max(
        0.0,
        inputs["monthly_income"] + inputs["additional_income"] - essential - lifestyle - total_emi,
    )
    scenario_surplus = max(
        0.0,
        monthly_income + inputs["additional_income"] - essential - lifestyle - total_emi,
    )

    monthly_investment = (
        payload.monthly_investment_override
        if payload.monthly_investment_override is not None
        else scenario_surplus * 0.6
    )
    baseline_investment = baseline_surplus * 0.6

    current_retirement_investments = sum(
        i["amount"] for i in inputs["investments"] if i["category"] != "emergency_fund"
    )

    baseline = calculate_retirement_readiness(
        current_age=inputs["current_age"],
        retirement_age=inputs["retirement_age"],
        current_monthly_expense=essential + lifestyle,
        current_retirement_investments=current_retirement_investments,
        planned_monthly_sip=baseline_investment,
        risk_tolerance=inputs["risk_tolerance"],
        inflation_rate=0.06,
    )

    scenario = calculate_retirement_readiness(
        current_age=inputs["current_age"],
        retirement_age=retirement_age,
        current_monthly_expense=essential + lifestyle,
        current_retirement_investments=current_retirement_investments,
        planned_monthly_sip=monthly_investment,
        risk_tolerance=inputs["risk_tolerance"],
        inflation_rate=inflation_rate,
        expected_return=payload.expected_return,
    )

    return {
        "baseline": {
            "retirement_corpus_target": baseline.retirement_corpus_target,
            "current_projected_corpus": baseline.current_projected_corpus,
            "retirement_gap": baseline.retirement_gap,
            "monthly_sip_required": baseline.monthly_sip_required,
            "retirement_readiness_percentage": baseline.retirement_readiness_percentage,
        },
        "scenario": {
            "retirement_corpus_target": scenario.retirement_corpus_target,
            "current_projected_corpus": scenario.current_projected_corpus,
            "retirement_gap": scenario.retirement_gap,
            "monthly_sip_required": scenario.monthly_sip_required,
            "retirement_readiness_percentage": scenario.retirement_readiness_percentage,
        },
        "additional_projected_wealth": round(
            scenario.current_projected_corpus - baseline.current_projected_corpus, 2
        ),
        "inputs_used": {
            "monthly_income": monthly_income,
            "monthly_investment": round(monthly_investment, 2),
            "retirement_age": retirement_age,
            "expected_annual_return": scenario.expected_annual_return,
            "inflation_rate": inflation_rate,
        },
    }
