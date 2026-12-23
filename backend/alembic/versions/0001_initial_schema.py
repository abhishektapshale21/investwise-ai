"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-08-27

"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True, index=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True, index=True),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
    )

    op.create_table(
        "financial_profiles",
        sa.Column("id", sa.Integer, primary_key=True, index=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False, unique=True),
        sa.Column("marital_status", sa.String(30), nullable=False, server_default="single"),
        sa.Column("dependents", sa.Integer, nullable=False, server_default="0"),
        sa.Column("current_age", sa.Integer, nullable=False),
        sa.Column("retirement_age", sa.Integer, nullable=False),
        sa.Column("income_stability", sa.String(30), nullable=False, server_default="stable"),
        sa.Column("risk_tolerance", sa.String(30), nullable=False, server_default="moderate"),
        sa.Column("risk_score", sa.Float, nullable=False, server_default="50"),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
    )

    op.create_table(
        "incomes",
        sa.Column("id", sa.Integer, primary_key=True, index=True),
        sa.Column("profile_id", sa.Integer, sa.ForeignKey("financial_profiles.id"), nullable=False, unique=True),
        sa.Column("monthly_income", sa.Float, nullable=False, server_default="0"),
        sa.Column("additional_income", sa.Float, nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
    )

    op.create_table(
        "expenses",
        sa.Column("id", sa.Integer, primary_key=True, index=True),
        sa.Column("profile_id", sa.Integer, sa.ForeignKey("financial_profiles.id"), nullable=False, unique=True),
        sa.Column("essential_expenses", sa.Float, nullable=False, server_default="0"),
        sa.Column("lifestyle_expenses", sa.Float, nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
    )

    op.create_table(
        "investments",
        sa.Column("id", sa.Integer, primary_key=True, index=True),
        sa.Column("profile_id", sa.Integer, sa.ForeignKey("financial_profiles.id"), nullable=False),
        sa.Column("category", sa.String(30), nullable=False),
        sa.Column("amount", sa.Float, nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
    )

    op.create_table(
        "debts",
        sa.Column("id", sa.Integer, primary_key=True, index=True),
        sa.Column("profile_id", sa.Integer, sa.ForeignKey("financial_profiles.id"), nullable=False),
        sa.Column("debt_type", sa.String(30), nullable=False),
        sa.Column("emi_amount", sa.Float, nullable=False, server_default="0"),
        sa.Column("outstanding_amount", sa.Float, nullable=False, server_default="0"),
        sa.Column("interest_rate", sa.Float, nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
    )

    op.create_table(
        "financial_goals",
        sa.Column("id", sa.Integer, primary_key=True, index=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("goal_type", sa.String(30), nullable=False),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("target_amount", sa.Float, nullable=False),
        sa.Column("target_date", sa.Date, nullable=False),
        sa.Column("priority", sa.String(10), nullable=False, server_default="medium"),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
    )

    op.create_table(
        "financial_plans",
        sa.Column("id", sa.Integer, primary_key=True, index=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("assumptions", sa.JSON, nullable=False, server_default="{}"),
        sa.Column("result", sa.JSON, nullable=False, server_default="{}"),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
    )

    op.create_table(
        "recommendation_history",
        sa.Column("id", sa.Integer, primary_key=True, index=True),
        sa.Column("plan_id", sa.Integer, sa.ForeignKey("financial_plans.id"), nullable=False),
        sa.Column("ai_explanation", sa.Text, nullable=True),
        sa.Column("source", sa.String(30), nullable=False, server_default="rule_based"),
        sa.Column("created_at", sa.DateTime, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("recommendation_history")
    op.drop_table("financial_plans")
    op.drop_table("financial_goals")
    op.drop_table("debts")
    op.drop_table("investments")
    op.drop_table("expenses")
    op.drop_table("incomes")
    op.drop_table("financial_profiles")
    op.drop_table("users")
