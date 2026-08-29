from datetime import datetime

from sqlalchemy import String, Float, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

DEBT_TYPES = ["home_loan", "car_loan", "education_loan", "credit_card", "other"]

# Debt types generally considered "high interest" for prioritization purposes.
HIGH_INTEREST_DEBT_TYPES = {"credit_card", "other"}


class Debt(Base):
    __tablename__ = "debts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("financial_profiles.id"), nullable=False)

    debt_type: Mapped[str] = mapped_column(String(30), nullable=False)
    emi_amount: Mapped[float] = mapped_column(Float, default=0.0)
    outstanding_amount: Mapped[float] = mapped_column(Float, default=0.0)
    interest_rate: Mapped[float] = mapped_column(Float, default=0.0)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    profile = relationship("FinancialProfile", back_populates="debts")
