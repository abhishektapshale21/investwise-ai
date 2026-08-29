from datetime import datetime

from sqlalchemy import String, Float, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

# Valid investment categories used across the app.
INVESTMENT_CATEGORIES = [
    "cash_savings",
    "emergency_fund",
    "fixed_deposit",
    "mutual_fund",
    "stocks",
    "ppf_epf",
    "gold",
    "other",
]


class Investment(Base):
    __tablename__ = "investments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("financial_profiles.id"), nullable=False)

    category: Mapped[str] = mapped_column(String(30), nullable=False)
    amount: Mapped[float] = mapped_column(Float, default=0.0)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    profile = relationship("FinancialProfile", back_populates="investments")
