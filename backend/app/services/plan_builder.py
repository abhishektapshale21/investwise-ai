"""
plan_builder.py

Small glue layer that turns a user's stored FinancialProfile + goals into the
keyword arguments expected by recommendation_engine.generate_financial_plan.
Kept separate from the API layer so both the /financial-plan and /simulator
endpoints can reuse it without duplicating the assembly logic.
"""

from sqlalchemy.orm import Session

from app.models.profile import FinancialProfile
from app.models.goal import FinancialGoal


def build_plan_inputs(db: Session, user_id: int) -> dict:
    profile = db.query(FinancialProfile).filter(FinancialProfile.user_id == user_id).first()
    if profile is None:
        raise ValueError("No financial profile found for this user. Please complete profile setup first.")

    goals = db.query(FinancialGoal).filter(FinancialGoal.user_id == user_id).all()

    current_emergency_fund = next(
        (i.amount for i in profile.investments if i.category == "emergency_fund"), 0.0
    )

    return {
        "current_age": profile.current_age,
        "retirement_age": profile.retirement_age,
        "dependents": profile.dependents,
        "income_stability": profile.income_stability,
        "risk_tolerance": profile.risk_tolerance,
        "monthly_income": profile.income.monthly_income if profile.income else 0.0,
        "additional_income": profile.income.additional_income if profile.income else 0.0,
        "essential_expenses": profile.expense.essential_expenses if profile.expense else 0.0,
        "lifestyle_expenses": profile.expense.lifestyle_expenses if profile.expense else 0.0,
        "debts": [
            {
                "debt_type": d.debt_type,
                "emi_amount": d.emi_amount,
                "outstanding_amount": d.outstanding_amount,
                "interest_rate": d.interest_rate,
            }
            for d in profile.debts
        ],
        "investments": [
            {"category": i.category, "amount": i.amount} for i in profile.investments
        ],
        "current_emergency_fund": current_emergency_fund,
        "goals": [
            {
                "id": g.id,
                "goal_type": g.goal_type,
                "name": g.name,
                "target_amount": g.target_amount,
                "target_date": g.target_date,
                "priority": g.priority,
            }
            for g in goals
        ],
    }
