from datetime import date
from typing import Optional, Literal

from pydantic import BaseModel, Field, field_validator, model_validator

IncomeStability = Literal["stable", "moderately_stable", "unstable"]
RiskTolerance = Literal["conservative", "moderate", "aggressive"]
MaritalStatus = Literal["single", "married", "divorced", "widowed"]
InvestmentCategory = Literal[
    "cash_savings", "emergency_fund", "fixed_deposit", "mutual_fund", "stocks", "ppf_epf", "gold", "other"
]
DebtType = Literal["home_loan", "car_loan", "education_loan", "credit_card", "other"]


class InvestmentIn(BaseModel):
    category: InvestmentCategory
    amount: float = Field(ge=0)


class DebtIn(BaseModel):
    debt_type: DebtType
    emi_amount: float = Field(ge=0)
    outstanding_amount: float = Field(ge=0, default=0)
    interest_rate: float = Field(ge=0, le=100, default=0)


class RiskQuestionnaireAnswers(BaseModel):
    # 1 (low risk appetite) - 5 (high risk appetite) style Likert answers
    comfort_with_market_drops: int = Field(ge=1, le=5, default=3)
    investment_time_horizon_years: int = Field(ge=0, le=60, default=10)
    reaction_to_10pct_loss: Literal["sell", "hold", "buy_more"] = "hold"
    prior_investment_experience: Literal["none", "some", "experienced"] = "some"


class FinancialProfileIn(BaseModel):
    # Step 1
    marital_status: MaritalStatus = "single"
    dependents: int = Field(ge=0, le=15, default=0)
    current_age: int = Field(ge=16, le=100)
    retirement_age: int = Field(ge=18, le=100)

    # Step 2
    monthly_income: float = Field(ge=0)
    additional_income: float = Field(ge=0, default=0)
    income_stability: IncomeStability = "stable"

    # Step 3
    essential_expenses: float = Field(ge=0)
    lifestyle_expenses: float = Field(ge=0, default=0)

    # Step 4
    investments: list[InvestmentIn] = Field(default_factory=list)
    current_emergency_fund: float = Field(ge=0, default=0)

    # Step 5
    debts: list[DebtIn] = Field(default_factory=list)

    # Step 6
    risk_tolerance: RiskTolerance = "moderate"
    risk_questionnaire: Optional[RiskQuestionnaireAnswers] = None

    @model_validator(mode="after")
    def validate_retirement_after_current_age(self):
        if self.retirement_age <= self.current_age:
            raise ValueError("retirement_age must be greater than current_age")
        return self


class FinancialProfileOut(FinancialProfileIn):
    id: int
    risk_score: float

    class Config:
        from_attributes = True


class GoalIn(BaseModel):
    goal_type: Literal[
        "retirement", "house", "car", "child_education", "marriage",
        "vacation", "emergency_fund", "wealth_creation", "custom",
    ]
    name: str = Field(min_length=1, max_length=150)
    target_amount: float = Field(gt=0)
    target_date: date
    priority: Literal["low", "medium", "high"] = "medium"

    @field_validator("target_date")
    @classmethod
    def target_date_in_future(cls, v: date) -> date:
        if v <= date.today():
            raise ValueError("target_date must be in the future")
        return v


class GoalOut(GoalIn):
    id: int

    class Config:
        from_attributes = True
