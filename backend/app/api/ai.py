from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.models.plan import FinancialPlan, RecommendationHistory
from app.schemas.plan import AIExplainRequest
from app.services.ai_explainer import explain_plan

router = APIRouter(prefix="/api/ai", tags=["ai"])


@router.post("/explain-plan", response_model=None)
def explain_plan_endpoint(
    payload: AIExplainRequest = AIExplainRequest(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(FinancialPlan).filter(FinancialPlan.user_id == current_user.id)
    if payload.plan_id is not None:
        plan = query.filter(FinancialPlan.id == payload.plan_id).first()
    else:
        plan = query.order_by(FinancialPlan.created_at.desc()).first()

    if plan is None:
        raise HTTPException(
            status_code=404,
            detail="No financial plan found. Generate a plan first via /api/financial-plan/generate.",
        )

    result = explain_plan(plan.result)

    history = RecommendationHistory(plan_id=plan.id, ai_explanation=result["explanation"], source=result["source"])
    db.add(history)
    db.commit()

    return {"plan_id": plan.id, **result}
