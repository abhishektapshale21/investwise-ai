"""
plan_builder.py

Small glue layer that turns a user's stored User profile + goals into the
keyword arguments expected by recommendation_engine.generate_financial_plan.
Kept separate from the API layer so both the /financial-plan and /simulator
endpoints can reuse it without duplicating the assembly logic.
"""

from sqlalchemy.orm import Session

from app.models.user import User
from app.models.goal import FinancialGoal


def build_plan_inputs(db: Session, user_id: int) -> dict:
    user = db.query(User).filter(User.id == user_id).first()
    if user is None or (not user.profile_completed and user.current_age is None):
        raise ValueError("No financial profile found for this user. Please complete profile setup first.")

    goals = db.query(FinancialGoal).filter(FinancialGoal.user_id == user_id).all()

    investments = [
        {"category": i["category"], "amount": i["amount"]}
        for i in (user.investments or [])
        if i.get("category") != "emergency_fund"
    ]
    current_emergency_fund = user.current_emergency_fund or 0.0
    if current_emergency_fund > 0:
        investments.append({"category": "emergency_fund", "amount": current_emergency_fund})

    return {
        "current_age": user.current_age,
        "retirement_age": user.retirement_age,
        "dependents": user.dependents or 0,
        "income_stability": user.income_stability or "stable",
        "risk_tolerance": user.risk_tolerance or "moderate",
        "monthly_income": user.monthly_income or 0.0,
        "additional_income": user.additional_income or 0.0,
        "essential_expenses": user.essential_expenses or 0.0,
        "lifestyle_expenses": user.lifestyle_expenses or 0.0,
        "debts": [
            {
                "debt_type": d["debt_type"],
                "emi_amount": d.get("emi_amount", 0.0),
                "outstanding_amount": d.get("outstanding_amount", 0.0),
                "interest_rate": d.get("interest_rate", 0.0),
            }
            for d in (user.debts or [])
        ],
        "investments": investments,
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
