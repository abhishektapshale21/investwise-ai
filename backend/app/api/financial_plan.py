from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.models.plan import FinancialPlan
from app.schemas.plan import PlanGenerateRequest
from app.services.plan_builder import build_plan_inputs
from app.services.recommendation_engine import generate_financial_plan

router = APIRouter(prefix="/api/financial-plan", tags=["financial-plan"])


@router.post("/generate", response_model=None)
def generate_plan(
    payload: PlanGenerateRequest = PlanGenerateRequest(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        plan_inputs = build_plan_inputs(db, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    assumptions = payload.assumptions
    result = generate_financial_plan(
        **plan_inputs,
        inflation_rate=assumptions.inflation_rate,
        safe_withdrawal_rate=assumptions.safe_withdrawal_rate,
        expected_return_override=assumptions.expected_annual_return,
    )

    plan = FinancialPlan(user_id=current_user.id, assumptions=assumptions.model_dump(), result=result)
    db.add(plan)
    db.commit()
    db.refresh(plan)

    return {"plan_id": plan.id, "created_at": plan.created_at.isoformat(), **result}


@router.get("/latest", response_model=None)
def get_latest_plan(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    plan = (
        db.query(FinancialPlan)
        .filter(FinancialPlan.user_id == current_user.id)
        .order_by(FinancialPlan.created_at.desc())
        .first()
    )
    if plan is None:
        raise HTTPException(status_code=404, detail="No financial plan has been generated yet.")

    return {"plan_id": plan.id, "created_at": plan.created_at.isoformat(), **plan.result}
