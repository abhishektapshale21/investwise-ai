from datetime import datetime

from sqlalchemy import Float, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Expense(Base):
    __tablename__ = "expenses"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("financial_profiles.id"), unique=True, nullable=False)

    essential_expenses: Mapped[float] = mapped_column(Float, default=0.0)
    lifestyle_expenses: Mapped[float] = mapped_column(Float, default=0.0)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    profile = relationship("FinancialProfile", back_populates="expense")

    @property
    def total_monthly_expenses(self) -> float:
        return (self.essential_expenses or 0.0) + (self.lifestyle_expenses or 0.0)
