from datetime import datetime

from sqlalchemy import Float, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Income(Base):
    __tablename__ = "incomes"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("financial_profiles.id"), unique=True, nullable=False)

    monthly_income: Mapped[float] = mapped_column(Float, default=0.0)
    additional_income: Mapped[float] = mapped_column(Float, default=0.0)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    profile = relationship("FinancialProfile", back_populates="income")

    @property
    def total_monthly_income(self) -> float:
        return (self.monthly_income or 0.0) + (self.additional_income or 0.0)
