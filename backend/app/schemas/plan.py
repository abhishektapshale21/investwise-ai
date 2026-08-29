from typing import Optional

from pydantic import BaseModel, Field


class PlanAssumptions(BaseModel):
    inflation_rate: float = Field(default=0.06, ge=0, le=0.3)
    safe_withdrawal_rate: float = Field(default=0.04, gt=0, le=0.15)
    expected_annual_return: Optional[float] = Field(default=None, ge=0, le=0.35)


class PlanGenerateRequest(BaseModel):
    assumptions: PlanAssumptions = PlanAssumptions()


class SimulatorRequest(BaseModel):
    monthly_income: Optional[float] = Field(default=None, ge=0)
    monthly_investment_override: Optional[float] = Field(default=None, ge=0)
    retirement_age: Optional[int] = Field(default=None, ge=18, le=100)
    expected_return: Optional[float] = Field(default=None, ge=0, le=0.35)
    inflation_rate: Optional[float] = Field(default=None, ge=0, le=0.3)


class AIExplainRequest(BaseModel):
    plan_id: Optional[int] = None
