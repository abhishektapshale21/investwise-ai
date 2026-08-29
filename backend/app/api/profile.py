from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.models.profile import FinancialProfile
from app.models.income import Income
from app.models.expense import Expense
from app.models.investment import Investment
from app.models.debt import Debt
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
    profile = db.query(FinancialProfile).filter(FinancialProfile.user_id == current_user.id).first()
    risk_score = _risk_score(payload)

    if profile is None:
        profile = FinancialProfile(user_id=current_user.id)
        db.add(profile)

    profile.marital_status = payload.marital_status
    profile.dependents = payload.dependents
    profile.current_age = payload.current_age
    profile.retirement_age = payload.retirement_age
    profile.income_stability = payload.income_stability
    profile.risk_tolerance = payload.risk_tolerance
    profile.risk_score = risk_score
    db.flush()

    if profile.income is None:
        profile.income = Income(profile_id=profile.id)
    profile.income.monthly_income = payload.monthly_income
    profile.income.additional_income = payload.additional_income

    if profile.expense is None:
        profile.expense = Expense(profile_id=profile.id)
    profile.expense.essential_expenses = payload.essential_expenses
    profile.expense.lifestyle_expenses = payload.lifestyle_expenses

    db.query(Investment).filter(Investment.profile_id == profile.id).delete()
    for inv in payload.investments:
        if inv.category != "emergency_fund":
            db.add(Investment(profile_id=profile.id, category=inv.category, amount=inv.amount))

    # current_emergency_fund is stored as an investment row with category "emergency_fund"
    db.add(Investment(profile_id=profile.id, category="emergency_fund", amount=payload.current_emergency_fund))

    db.query(Debt).filter(Debt.profile_id == profile.id).delete()
    for debt in payload.debts:
        db.add(Debt(
            profile_id=profile.id,
            debt_type=debt.debt_type,
            emi_amount=debt.emi_amount,
            outstanding_amount=debt.outstanding_amount,
            interest_rate=debt.interest_rate,
        ))

    db.commit()
    db.refresh(profile)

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

    return _serialize_profile(profile)


@router.get("", response_model=None)
def get_profile(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    profile = db.query(FinancialProfile).filter(FinancialProfile.user_id == current_user.id).first()
    if profile is None:
        raise HTTPException(status_code=404, detail="No financial profile found. Please complete profile setup first.")
    return _serialize_profile(profile)


@router.put("", response_model=None)
def update_profile(
    payload: FinancialProfileIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_or_update_profile(payload, db, current_user)


def _serialize_profile(profile: FinancialProfile) -> dict:
    return {
        "id": profile.id,
        "marital_status": profile.marital_status,
        "dependents": profile.dependents,
        "current_age": profile.current_age,
        "retirement_age": profile.retirement_age,
        "income_stability": profile.income_stability,
        "risk_tolerance": profile.risk_tolerance,
        "risk_score": profile.risk_score,
        "monthly_income": profile.income.monthly_income if profile.income else 0,
        "additional_income": profile.income.additional_income if profile.income else 0,
        "essential_expenses": profile.expense.essential_expenses if profile.expense else 0,
        "lifestyle_expenses": profile.expense.lifestyle_expenses if profile.expense else 0,
        "investments": [
            {"category": i.category, "amount": i.amount}
            for i in profile.investments if i.category != "emergency_fund"
        ],
        "current_emergency_fund": next(
            (i.amount for i in profile.investments if i.category == "emergency_fund"), 0.0
        ),
        "debts": [
            {
                "debt_type": d.debt_type,
                "emi_amount": d.emi_amount,
                "outstanding_amount": d.outstanding_amount,
                "interest_rate": d.interest_rate,
            }
            for d in profile.debts
        ],
    }
