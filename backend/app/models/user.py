from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class User(Base):
    """
    Consolidated user account and financial profile table.
    Holds authentication credentials alongside income, expenses,
    investments, debts, and risk tolerance in a single table.
    """

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)

    # Financial profile fields
    profile_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    marital_status: Mapped[str] = mapped_column(String(30), default="single")
    dependents: Mapped[int] = mapped_column(Integer, default=0)
    current_age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    retirement_age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    income_stability: Mapped[str] = mapped_column(String(30), default="stable")
    risk_tolerance: Mapped[str] = mapped_column(String(30), default="moderate")
    risk_score: Mapped[float] = mapped_column(Float, default=50.0)

    # Income & Expenses
    monthly_income: Mapped[float] = mapped_column(Float, default=0.0)
    additional_income: Mapped[float] = mapped_column(Float, default=0.0)
    essential_expenses: Mapped[float] = mapped_column(Float, default=0.0)
    lifestyle_expenses: Mapped[float] = mapped_column(Float, default=0.0)

    # Investments & Debts stored as structured JSON arrays
    current_emergency_fund: Mapped[float] = mapped_column(Float, default=0.0)
    investments: Mapped[list] = mapped_column(JSON, default=list)
    debts: Mapped[list] = mapped_column(JSON, default=list)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    goals = relationship("FinancialGoal", back_populates="user", cascade="all, delete-orphan")
    plans = relationship("FinancialPlan", back_populates="user", cascade="all, delete-orphan")
