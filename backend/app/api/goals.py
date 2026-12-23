from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.models.goal import FinancialGoal
from app.schemas.profile import GoalIn, GoalOut

router = APIRouter(prefix="/api/goals", tags=["goals"])


@router.post("", response_model=GoalOut, status_code=201)
def create_goal(payload: GoalIn, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    goal = FinancialGoal(user_id=current_user.id, **payload.model_dump())
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return goal


@router.get("", response_model=list[GoalOut])
def list_goals(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(FinancialGoal).filter(FinancialGoal.user_id == current_user.id).all()


@router.put("/{goal_id}", response_model=GoalOut)
def update_goal(
    goal_id: int, payload: GoalIn, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    goal = db.query(FinancialGoal).filter(
        FinancialGoal.id == goal_id, FinancialGoal.user_id == current_user.id
    ).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found.")

    for key, value in payload.model_dump().items():
        setattr(goal, key, value)

    db.commit()
    db.refresh(goal)
    return goal


@router.delete("/{goal_id}", status_code=204)
def delete_goal(goal_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    goal = db.query(FinancialGoal).filter(
        FinancialGoal.id == goal_id, FinancialGoal.user_id == current_user.id
    ).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found.")
    db.delete(goal)
    db.commit()
    return None
