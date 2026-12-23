"""
Seeds the database with a demo user and generates a full financial plan for
them, so the app has realistic data to explore immediately after setup.

Run with:  python -m app.seed
"""
from datetime import date

from app.core.security import hash_password
from app.database.session import SessionLocal
from app.models.user import User
from app.models.goal import FinancialGoal
from app.models.plan import FinancialPlan
from app.services.plan_builder import build_plan_inputs
from app.services.recommendation_engine import generate_financial_plan

DEMO_EMAIL = "demo@investwise.ai"
DEMO_PASSWORD = "Demo@1234"


def seed():
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == DEMO_EMAIL).first()
        if existing:
            print(f"Demo user already exists ({DEMO_EMAIL}). Skipping seed.")
            return

        user = User(
            name="Demo User",
            email=DEMO_EMAIL,
            hashed_password=hash_password(DEMO_PASSWORD),
            profile_completed=True,
            marital_status="single",
            dependents=2,
            current_age=25,
            retirement_age=60,
            income_stability="stable",
            risk_tolerance="moderate",
            risk_score=65.0,
            monthly_income=80000.0,
            additional_income=0.0,
            essential_expenses=25000.0,
            lifestyle_expenses=10000.0,
            current_emergency_fund=100000.0,
            investments=[
                {"category": "mutual_fund", "amount": 250000.0},
                {"category": "ppf_epf", "amount": 150000.0},
                {"category": "cash_savings", "amount": 100000.0},
            ],
            debts=[
                {
                    "debt_type": "home_loan",
                    "emi_amount": 10000.0,
                    "outstanding_amount": 1200000.0,
                    "interest_rate": 8.5,
                }
            ],
        )
        db.add(user)
        db.flush()

        db.add(FinancialGoal(
            user_id=user.id, goal_type="retirement", name="Comfortable Retirement",
            target_amount=30000000, target_date=date(2061, 1, 1), priority="high",
        ))
        db.add(FinancialGoal(
            user_id=user.id, goal_type="house", name="Buy a House",
            target_amount=5000000, target_date=date(2031, 1, 1), priority="high",
        ))
        db.add(FinancialGoal(
            user_id=user.id, goal_type="child_education", name="Child's Education",
            target_amount=2500000, target_date=date(2041, 1, 1), priority="medium",
        ))

        db.commit()

        # Generate an initial financial plan for the demo user.
        plan_inputs = build_plan_inputs(db, user.id)
        result = generate_financial_plan(**plan_inputs)
        plan = FinancialPlan(
            user_id=user.id,
            assumptions={"inflation_rate": 0.06, "safe_withdrawal_rate": 0.04, "expected_annual_return": None},
            result=result,
        )
        db.add(plan)
        db.commit()

        print(f"Seeded demo user: {DEMO_EMAIL} / {DEMO_PASSWORD}")
        print(f"Generated financial plan #{plan.id} for the demo user.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
