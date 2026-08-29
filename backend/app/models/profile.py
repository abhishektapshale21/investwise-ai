from datetime import datetime

from sqlalchemy import String, Integer, Float, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class FinancialProfile(Base):
    __tablename__ = "financial_profiles"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, nullable=False)

    # Step 1: Personal information
    marital_status: Mapped[str] = mapped_column(String(30), default="single")
    dependents: Mapped[int] = mapped_column(Integer, default=0)
    current_age: Mapped[int] = mapped_column(Integer, nullable=False)
    retirement_age: Mapped[int] = mapped_column(Integer, nullable=False)

    # Step 2: Income stability
    income_stability: Mapped[str] = mapped_column(String(30), default="stable")

    # Step 6: Risk profile
    risk_tolerance: Mapped[str] = mapped_column(String(30), default="moderate")
    risk_score: Mapped[float] = mapped_column(Float, default=50.0)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    user = relationship("User", back_populates="profile")
    income = relationship("Income", back_populates="profile", uselist=False, cascade="all, delete-orphan")
    expense = relationship("Expense", back_populates="profile", uselist=False, cascade="all, delete-orphan")
    investments = relationship("Investment", back_populates="profile", cascade="all, delete-orphan")
    debts = relationship("Debt", back_populates="profile", cascade="all, delete-orphan")
