from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.models.plan import FinancialPlan
from app.schemas.profile import FinancialProfileIn
from app.services.plan_builder import build_plan_inputs
from app.services.recommendation_engine import generate_financial_plan

router = APIRouter(prefix="/api/profile", tags=["profile"])


def _risk_score(profile_in: FinancialProfileIn) -> float:
    """
    Blend the questionnaire answers with objective factors (age, time to
    retirement, dependents, income stability, debt level) into a single
    0-100 risk capacity score. Higher = greater capacity/tolerance for risk.
    """
    score = 50.0

    years_to_retirement = profile_in.retirement_age - profile_in.current_age
    score += min(20, years_to_retirement * 0.7)

    score -= min(15, profile_in.dependents * 3)

    stability_adjustment = {"stable": 10, "moderately_stable": 0, "unstable": -15}
    score += stability_adjustment.get(profile_in.income_stability, 0)

    total_emi = sum(d.emi_amount for d in profile_in.debts)
    income = profile_in.monthly_income + profile_in.additional_income
    dti = (total_emi / income * 100) if income > 0 else 0
    if dti > 50:
        score -= 20
    elif dti > 35:
        score -= 10
    elif dti > 20:
        score -= 3

    if profile_in.risk_questionnaire:
        q = profile_in.risk_questionnaire
        score += (q.comfort_with_market_drops - 3) * 4
        reaction_adjustment = {"sell": -10, "hold": 0, "buy_more": 10}
        score += reaction_adjustment.get(q.reaction_to_10pct_loss, 0)
        experience_adjustment = {"none": -5, "some": 0, "experienced": 8}
        score += experience_adjustment.get(q.prior_investment_experience, 0)

    return round(max(0.0, min(100.0, score)), 2)


@router.post("", response_model=None)
def create_or_update_profile(
    payload: FinancialProfileIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    risk_score = _risk_score(payload)

    current_user.profile_completed = True
    current_user.marital_status = payload.marital_status
    current_user.dependents = payload.dependents
    current_user.current_age = payload.current_age
    current_user.retirement_age = payload.retirement_age
    current_user.income_stability = payload.income_stability
    current_user.risk_tolerance = payload.risk_tolerance
    current_user.risk_score = risk_score
    current_user.monthly_income = payload.monthly_income
    current_user.additional_income = payload.additional_income
    current_user.essential_expenses = payload.essential_expenses
    current_user.lifestyle_expenses = payload.lifestyle_expenses
    current_user.current_emergency_fund = payload.current_emergency_fund
    current_user.investments = [
        {"category": inv.category, "amount": inv.amount}
        for inv in payload.investments
        if inv.category != "emergency_fund"
    ]
    current_user.debts = [
        {
            "debt_type": debt.debt_type,
            "emi_amount": debt.emi_amount,
            "outstanding_amount": debt.outstanding_amount,
            "interest_rate": debt.interest_rate,
        }
        for debt in payload.debts
    ]

    db.commit()
    db.refresh(current_user)

    # Automatically generate/refresh the financial plan so dashboard and recommendations update immediately
    try:
        plan_inputs = build_plan_inputs(db, current_user.id)
        latest_plan = (
            db.query(FinancialPlan)
            .filter(FinancialPlan.user_id == current_user.id)
            .order_by(FinancialPlan.created_at.desc())
            .first()
        )
        assumptions = latest_plan.assumptions if (latest_plan and latest_plan.assumptions) else {
            "inflation_rate": 0.06,
            "safe_withdrawal_rate": 0.04,
            "expected_annual_return": None,
        }
        result = generate_financial_plan(
            **plan_inputs,
            inflation_rate=assumptions.get("inflation_rate", 0.06),
            safe_withdrawal_rate=assumptions.get("safe_withdrawal_rate", 0.04),
            expected_return_override=assumptions.get("expected_annual_return"),
        )
        new_plan = FinancialPlan(user_id=current_user.id, assumptions=assumptions, result=result)
        db.add(new_plan)
        db.commit()
    except Exception:
        pass

    return _serialize_profile(current_user)


@router.get("", response_model=None)
def get_profile(current_user: User = Depends(get_current_user)):
    if not current_user.profile_completed and current_user.current_age is None:
        raise HTTPException(status_code=404, detail="No financial profile found. Please complete profile setup first.")
    return _serialize_profile(current_user)


@router.put("", response_model=None)
def update_profile(
    payload: FinancialProfileIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_or_update_profile(payload, db, current_user)


def _serialize_profile(user: User) -> dict:
    return {
        "id": user.id,
        "marital_status": user.marital_status or "single",
        "dependents": user.dependents or 0,
        "current_age": user.current_age,
        "retirement_age": user.retirement_age,
        "income_stability": user.income_stability or "stable",
        "risk_tolerance": user.risk_tolerance or "moderate",
        "risk_score": user.risk_score or 50.0,
        "monthly_income": user.monthly_income or 0.0,
        "additional_income": user.additional_income or 0.0,
        "essential_expenses": user.essential_expenses or 0.0,
        "lifestyle_expenses": user.lifestyle_expenses or 0.0,
        "investments": [
            {"category": i["category"], "amount": i["amount"]}
            for i in (user.investments or [])
            if i.get("category") != "emergency_fund"
        ],
        "current_emergency_fund": user.current_emergency_fund or 0.0,
        "debts": list(user.debts or []),
    }
