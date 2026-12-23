"""consolidate user data into users table and drop live/unnecessary tables

Revision ID: 0002_consolidate
Revises: 57e0a7bcedb1
Create Date: 2026-12-23

"""
import json
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0002_consolidate"
down_revision: Union[str, None] = "57e0a7bcedb1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLES_TO_DROP = [
    # Consolidated user/plan tables
    "recommendation_history",
    "debts",
    "investments",
    "expenses",
    "incomes",
    "financial_profiles",
    # Live-fetched market intelligence tables
    "portfolio_news_impacts",
    "news_sentiments",
    "market_news",
    "market_sentiment_snapshots",
    "sector_sentiments",
    # Live-fetched stock & mutual fund tables
    "stock_rankings",
    "stock_performance_metrics",
    "stock_fundamentals",
    "stock_daily_prices",
    "stocks",
    "mutual_fund_rankings",
    "mutual_fund_performance_metrics",
    "mutual_fund_navs",
    "mutual_funds",
    "market_update_logs",
    # File-backed metrics tables
    "model_predictions",
    "model_metric_snapshots",
    "user_feedbacks",
]


def upgrade() -> None:
    # 1. Add consolidated profile columns to users
    op.add_column("users", sa.Column("profile_completed", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("users", sa.Column("marital_status", sa.String(30), nullable=False, server_default="single"))
    op.add_column("users", sa.Column("dependents", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("users", sa.Column("current_age", sa.Integer(), nullable=True))
    op.add_column("users", sa.Column("retirement_age", sa.Integer(), nullable=True))
    op.add_column("users", sa.Column("income_stability", sa.String(30), nullable=False, server_default="stable"))
    op.add_column("users", sa.Column("risk_tolerance", sa.String(30), nullable=False, server_default="moderate"))
    op.add_column("users", sa.Column("risk_score", sa.Float(), nullable=False, server_default="50"))
    op.add_column("users", sa.Column("monthly_income", sa.Float(), nullable=False, server_default="0"))
    op.add_column("users", sa.Column("additional_income", sa.Float(), nullable=False, server_default="0"))
    op.add_column("users", sa.Column("essential_expenses", sa.Float(), nullable=False, server_default="0"))
    op.add_column("users", sa.Column("lifestyle_expenses", sa.Float(), nullable=False, server_default="0"))
    op.add_column("users", sa.Column("current_emergency_fund", sa.Float(), nullable=False, server_default="0"))
    op.add_column("users", sa.Column("investments", sa.JSON(), nullable=False, server_default="[]"))
    op.add_column("users", sa.Column("debts", sa.JSON(), nullable=False, server_default="[]"))

    # 2. Add AI explanation columns directly onto financial_plans
    op.add_column("financial_plans", sa.Column("ai_explanation", sa.Text(), nullable=True))
    op.add_column("financial_plans", sa.Column("ai_source", sa.String(30), nullable=True))

    # 3. Copy existing user profile, income, expense, investments, debts, and AI explanations
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing_tables = set(inspector.get_table_names())

    if "financial_profiles" in existing_tables:
        profiles = bind.execute(
            sa.text(
                "SELECT id, user_id, marital_status, dependents, current_age, retirement_age, "
                "income_stability, risk_tolerance, risk_score FROM financial_profiles"
            )
        ).fetchall()

        for p in profiles:
            pid, uid = p[0], p[1]
            monthly_inc, add_inc = 0.0, 0.0
            if "incomes" in existing_tables:
                inc_row = bind.execute(
                    sa.text("SELECT monthly_income, additional_income FROM incomes WHERE profile_id = :pid"),
                    {"pid": pid},
                ).fetchone()
                if inc_row:
                    monthly_inc, add_inc = float(inc_row[0] or 0), float(inc_row[1] or 0)

            ess_exp, life_exp = 0.0, 0.0
            if "expenses" in existing_tables:
                exp_row = bind.execute(
                    sa.text("SELECT essential_expenses, lifestyle_expenses FROM expenses WHERE profile_id = :pid"),
                    {"pid": pid},
                ).fetchone()
                if exp_row:
                    ess_exp, life_exp = float(exp_row[0] or 0), float(exp_row[1] or 0)

            ef_amt = 0.0
            inv_list = []
            if "investments" in existing_tables:
                inv_rows = bind.execute(
                    sa.text("SELECT category, amount FROM investments WHERE profile_id = :pid"),
                    {"pid": pid},
                ).fetchall()
                for cat, amt in inv_rows:
                    if cat == "emergency_fund":
                        ef_amt += float(amt or 0)
                    else:
                        inv_list.append({"category": cat, "amount": float(amt or 0)})

            debt_list = []
            if "debts" in existing_tables:
                debt_rows = bind.execute(
                    sa.text("SELECT debt_type, emi_amount, outstanding_amount, interest_rate FROM debts WHERE profile_id = :pid"),
                    {"pid": pid},
                ).fetchall()
                for dtype, emi, outst, irate in debt_rows:
                    debt_list.append({
                        "debt_type": dtype,
                        "emi_amount": float(emi or 0),
                        "outstanding_amount": float(outst or 0),
                        "interest_rate": float(irate or 0),
                    })

            bind.execute(
                sa.text(
                    "UPDATE users SET "
                    "profile_completed = TRUE, marital_status = :ms, dependents = :dep, "
                    "current_age = :cage, retirement_age = :rage, income_stability = :istab, "
                    "risk_tolerance = :rtol, risk_score = :rscore, "
                    "monthly_income = :minc, additional_income = :ainc, "
                    "essential_expenses = :eexp, lifestyle_expenses = :lexp, "
                    "current_emergency_fund = :ef, investments = CAST(:invs AS JSON), debts = CAST(:debts AS JSON) "
                    "WHERE id = :uid"
                ),
                {
                    "ms": p[2], "dep": p[3], "cage": p[4], "rage": p[5],
                    "istab": p[6], "rtol": p[7], "rscore": p[8],
                    "minc": monthly_inc, "ainc": add_inc, "eexp": ess_exp, "lexp": life_exp,
                    "ef": ef_amt, "invs": json.dumps(inv_list), "debts": json.dumps(debt_list),
                    "uid": uid,
                },
            )

    if "recommendation_history" in existing_tables:
        rec_rows = bind.execute(
            sa.text(
                "SELECT DISTINCT ON (plan_id) plan_id, ai_explanation, source "
                "FROM recommendation_history ORDER BY plan_id, created_at DESC"
            )
        ).fetchall()
        for plan_id, exp_text, src in rec_rows:
            bind.execute(
                sa.text("UPDATE financial_plans SET ai_explanation = :exp, ai_source = :src WHERE id = :pid"),
                {"exp": exp_text, "src": src, "pid": plan_id},
            )

    # 4. Drop consolidated, live-fetched, and unused tables
    for tbl in TABLES_TO_DROP:
        if tbl in existing_tables:
            op.drop_table(tbl)


def downgrade() -> None:
    pass
