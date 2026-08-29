from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class FinancialPlan(Base):
    """
    Stores a snapshot of a generated deterministic financial plan (the full
    output of the recommendation engine) so it can be retrieved later without
    recomputation, and so historical plans can be compared over time.
    """

    __tablename__ = "financial_plans"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)

    assumptions: Mapped[dict] = mapped_column(JSON, default=dict)
    result: Mapped[dict] = mapped_column(JSON, default=dict)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    user = relationship("User", back_populates="plans")
    recommendation_history = relationship(
        "RecommendationHistory", back_populates="plan", cascade="all, delete-orphan"
    )


class RecommendationHistory(Base):
    """
    Stores AI-generated natural-language explanations tied to a specific
    deterministic FinancialPlan snapshot. The AI never overwrites or
    recomputes the numbers in FinancialPlan.result.
    """

    __tablename__ = "recommendation_history"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    plan_id: Mapped[int] = mapped_column(ForeignKey("financial_plans.id"), nullable=False)

    ai_explanation: Mapped[str] = mapped_column(Text, nullable=True)
    source: Mapped[str] = mapped_column(default="rule_based")  # "llm" or "rule_based"

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    plan = relationship("FinancialPlan", back_populates="recommendation_history")
