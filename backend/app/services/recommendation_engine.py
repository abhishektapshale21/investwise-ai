"""
recommendation_engine.py

Orchestrates every other deterministic service into a single structured
financial plan. This is the ONLY module the API layer should call to
generate a plan — it is the single source of truth for what gets shown to
the user and what gets sent to the AI explanation layer.

Priority order money should be directed toward (used to order
`priority_actions` and to gate aggressive investment recommendations):

  1. Essential expenses
  2. Minimum debt/EMI obligations
  3. Emergency fund
  4. High-interest debt repayment
  5. Insurance / financial protection
  6. Retirement investment
  7. High-priority goals
  8. Medium-priority goals
  9. Low-priority goals
  10. Additional wealth creation
"""

from dataclasses import asdict
from datetime import date
from typing import Optional

from app.services.financial_engine import (
    calculate_monthly_surplus,
    calculate_savings_rate,
    calculate_emergency_fund,
    calculate_debt_to_income_ratio,
    expected_return_for_risk,
)
from app.services.retirement_calculator import calculate_retirement_readiness
from app.services.asset_allocation import calculate_asset_allocation
from app.services.health_score import calculate_financial_health_score
from app.services.goal_calculator import calculate_goal_sip, aggregate_goal_requirements, GoalCalculationResult

DISCLAIMER = (
    "This plan is generated for educational and financial-planning purposes only. "
    "It is not personalized advice from a licensed financial advisor, does not guarantee any "
    "investment returns, and all expected-return and inflation figures are configurable "
    "assumptions, not promises. Please consult a certified financial advisor before making "
    "significant financial decisions."
)


def _has_high_interest_debt(debts: list[dict]) -> bool:
    HIGH_INTEREST_TYPES = {"credit_card", "other"}
    return any(d.get("debt_type") in HIGH_INTEREST_TYPES and d.get("outstanding_amount", 0) > 0 for d in debts)


def generate_financial_plan(
    *,
    current_age: int,
    retirement_age: int,
    dependents: int,
    income_stability: str,
    risk_tolerance: str,
    monthly_income: float,
    additional_income: float,
    essential_expenses: float,
    lifestyle_expenses: float,
    debts: list[dict],  # [{debt_type, emi_amount, outstanding_amount, interest_rate}]
    investments: list[dict],  # [{category, amount}]
    current_emergency_fund: float,
    goals: list[dict],  # [{id, goal_type, name, target_amount, target_date, priority}]
    inflation_rate: float = 0.06,
    safe_withdrawal_rate: float = 0.04,
    expected_return_override: Optional[float] = None,
    today: Optional[date] = None,
) -> dict:
    today = today or date.today()

    total_monthly_emi = round(sum(d.get("emi_amount", 0.0) for d in debts), 2)
    total_investments = round(sum(i.get("amount", 0.0) for i in investments), 2)
    retirement_earmarked_investments = round(
        sum(
            i.get("amount", 0.0)
            for i in investments
            if i.get("category") in ("mutual_fund", "stocks", "ppf_epf", "fixed_deposit", "gold", "other")
        ),
        2,
    )

    # --- 1 & 2: Monthly surplus & savings rate ---
    surplus_result = calculate_monthly_surplus(
        monthly_income=monthly_income,
        additional_income=additional_income,
        essential_expenses=essential_expenses,
        lifestyle_expenses=lifestyle_expenses,
        total_monthly_emi=total_monthly_emi,
    )
    savings_rate = calculate_savings_rate(surplus_result.monthly_surplus, surplus_result.total_monthly_income)

    # --- 3: Emergency fund ---
    ef_result = calculate_emergency_fund(
        essential_monthly_expenses=essential_expenses,
        income_stability=income_stability,
        current_emergency_fund=current_emergency_fund,
        dependents=dependents,
    )

    # --- 4: Debt-to-income ratio ---
    dti_result = calculate_debt_to_income_ratio(total_monthly_emi, surplus_result.total_monthly_income)
    high_interest_debt_present = _has_high_interest_debt(debts)

    # --- 5,6,7: Retirement (inflation-adjusted expenses, corpus, readiness) ---
    expected_return = (
        expected_return_override if expected_return_override is not None else expected_return_for_risk(risk_tolerance)
    )

    # Only invest what's left after funding the emergency fund gap this month
    # (a conservative planning assumption — see priority engine below for the
    # full waterfall logic used in `priority_actions`).
    monthly_investable = max(0.0, surplus_result.monthly_surplus)

    retirement_result = calculate_retirement_readiness(
        current_age=current_age,
        retirement_age=retirement_age,
        current_monthly_expense=essential_expenses + lifestyle_expenses,
        current_retirement_investments=retirement_earmarked_investments,
        planned_monthly_sip=monthly_investable * 0.6,  # planning assumption: 60% of surplus toward retirement by default
        risk_tolerance=risk_tolerance,
        inflation_rate=inflation_rate,
        safe_withdrawal_rate=safe_withdrawal_rate,
        expected_return=expected_return,
    )

    # --- 8: Goal-based SIPs ---
    goal_results: list[GoalCalculationResult] = []
    for g in goals:
        result = calculate_goal_sip(
            name=g["name"],
            goal_type=g["goal_type"],
            target_amount=g["target_amount"],
            target_date=g["target_date"],
            priority=g.get("priority", "medium"),
            risk_tolerance=risk_tolerance,
            today=today,
            inflation_rate=inflation_rate,
            goal_id=g.get("id"),
        )
        goal_results.append(result)

    goal_aggregate = aggregate_goal_requirements(goal_results)

    # --- Asset allocation ---
    allocation_result = calculate_asset_allocation(
        risk_tolerance=risk_tolerance,
        monthly_investable_amount=monthly_investable,
        age=current_age,
        years_until_retirement=retirement_result.years_remaining,
        dependents=dependents,
        debt_to_income_ratio=dti_result.debt_to_income_ratio,
        emergency_fund_adequate=ef_result.is_adequate,
    )

    # --- Financial health score ---
    investment_categories_with_balance = len({i["category"] for i in investments if i.get("amount", 0) > 0})
    health_result = calculate_financial_health_score(
        emergency_fund_gap=ef_result.emergency_fund_gap,
        emergency_fund_target=ef_result.emergency_fund_target,
        savings_rate=savings_rate,
        debt_to_income_ratio=dti_result.debt_to_income_ratio,
        retirement_readiness_percentage=retirement_result.retirement_readiness_percentage,
        investment_categories_with_balance=investment_categories_with_balance,
    )

    # --- Priority engine & funding-gap analysis ---
    total_required_monthly = round(
        ef_result.emergency_fund_gap / 12  # spread emergency-fund building over ~12 months as a planning default
        + retirement_result.monthly_sip_required
        + goal_aggregate["total_required_monthly_sip"],
        2,
    )
    funding_gap = round(max(0.0, total_required_monthly - monthly_investable), 2)

    priority_actions = _build_priority_actions(
        surplus_result=surplus_result,
        ef_result=ef_result,
        dti_result=dti_result,
        high_interest_debt_present=high_interest_debt_present,
        retirement_result=retirement_result,
        goal_results=goal_results,
        funding_gap=funding_gap,
    )

    warnings = _build_warnings(surplus_result, ef_result, dti_result, high_interest_debt_present, funding_gap)
    positive_insights = _build_positive_insights(savings_rate, ef_result, dti_result, retirement_result)

    financial_summary = {
        "total_monthly_income": surplus_result.total_monthly_income,
        "total_monthly_expenses": surplus_result.total_monthly_expenses,
        "total_monthly_emi": surplus_result.total_monthly_emi,
        "monthly_surplus": round(surplus_result.monthly_surplus, 2),
        "savings_rate": savings_rate,
        "total_current_investments": total_investments,
        "debt_to_income_ratio": dti_result.debt_to_income_ratio,
        "debt_classification": dti_result.classification,
    }

    emergency_fund_recommendation = {
        **asdict(ef_result),
        "recommendation_text": (
            f"Build an emergency fund of ₹{ef_result.emergency_fund_target:,.0f}. You currently have "
            f"₹{ef_result.current_emergency_fund:,.0f}, leaving a gap of ₹{ef_result.emergency_fund_gap:,.0f}."
            if not ef_result.is_adequate
            else "Your emergency fund already meets or exceeds the recommended target. Great foundation."
        ),
    }

    debt_recommendation = {
        **asdict(dti_result),
        "total_monthly_emi": total_monthly_emi,
        "high_interest_debt_present": high_interest_debt_present,
        "recommendation_text": (
            f"Your debt-to-income ratio is {dti_result.debt_to_income_ratio}%, which is considered "
            f"{dti_result.classification.lower()}."
            + (
                " Consider prioritizing high-interest debt before increasing equity exposure."
                if high_interest_debt_present or dti_result.classification in ("High", "Dangerous")
                else ""
            )
        ),
    }

    retirement_recommendation = {
        "current_age": retirement_result.current_age,
        "retirement_age": retirement_result.retirement_age,
        "years_remaining": retirement_result.years_remaining,
        "retirement_corpus_target": retirement_result.retirement_corpus_target,
        "current_projected_corpus": retirement_result.current_projected_corpus,
        "retirement_gap": retirement_result.retirement_gap,
        "monthly_sip_required": retirement_result.monthly_sip_required,
        "retirement_readiness_percentage": retirement_result.retirement_readiness_percentage,
        "expected_annual_return": retirement_result.expected_annual_return,
        "recommendation_text": f"Invest approximately ₹{retirement_result.monthly_sip_required:,.0f} per month toward retirement to reach your inflation-adjusted target.",
    }

    investment_allocation = {
        "risk_tolerance": allocation_result.risk_tolerance,
        "monthly_investable_amount": round(monthly_investable, 2),
        "percentages": allocation_result.percentages,
        "monthly_amounts": allocation_result.monthly_amounts,
        "adjustments_applied": allocation_result.adjustments_applied,
        "recommendation_text": (
            f"Allocate ₹{allocation_result.monthly_amounts.get('equity', 0):,.0f} to equity-oriented investments "
            f"and ₹{allocation_result.monthly_amounts.get('debt', 0):,.0f} to debt-oriented investments."
        ),
    }

    goal_recommendations = [
        {
            "goal_id": g.goal_id,
            "name": g.name,
            "goal_type": g.goal_type,
            "priority": g.priority,
            "years_remaining": g.years_remaining,
            "original_target_amount": g.original_target_amount,
            "inflation_adjusted_target": g.inflation_adjusted_target,
            "expected_annual_return": g.expected_annual_return,
            "required_monthly_sip": g.required_monthly_sip,
        }
        for g in goal_results
    ]

    # --- STEP 9: Fetch current market intelligence ---
    from app.services.market_intelligence.market_context_engine import market_context_engine
    market_context_data = market_context_engine.get_sync_market_context()

    # --- STEP 10: Use market intelligence ONLY to generate tactical insights and explanations ---
    # IMPORTANT: Strategic allocation is NEVER altered by daily market news
    tactical_insights = market_context_engine.generate_tactical_insights(
        market_context=market_context_data,
        strategic_allocation=investment_allocation,
        risk_tolerance=risk_tolerance,
    )

    market_context_summary = {
        "sentiment": market_context_data.get("overall_sentiment", "Neutral"),
        "sentiment_score": market_context_data.get("sentiment_score", 0.0),
        "risk_level": market_context_data.get("market_risk_level", "Medium"),
        "market_regime": market_context_data.get("market_regime", "Neutral"),
        "important_news": market_context_data.get("important_news", [])[:5],
        "positive_factors": market_context_data.get("positive_factors", []),
        "negative_factors": market_context_data.get("negative_factors", []),
        "economic_indicators": market_context_data.get("economic_indicators", {}),
        "is_live": market_context_data.get("is_live", True),
    }

    # --- STEP 11: Generate the final structured recommendation ---
    financial_plan_details = {
        "generated_at": today.isoformat(),
        "assumptions": {
            "inflation_rate": inflation_rate,
            "safe_withdrawal_rate": safe_withdrawal_rate,
            "expected_annual_return": expected_return,
        },
        "financial_summary": financial_summary,
        "emergency_fund_recommendation": emergency_fund_recommendation,
        "debt_recommendation": debt_recommendation,
        "retirement_recommendation": retirement_recommendation,
        "goal_recommendations": goal_recommendations,
        "goal_summary": goal_aggregate,
        "financial_health_score": {
            **asdict(health_result),
        },
        "funding_gap_analysis": {
            "total_required_monthly_investment": total_required_monthly,
            "available_monthly_surplus": round(monthly_investable, 2),
            "funding_gap": funding_gap,
            "is_fully_funded": funding_gap <= 0,
        },
        "positive_insights": positive_insights,
    }

    return {
        # Structured top-level fields
        "financial_plan": financial_plan_details,
        "strategic_allocation": investment_allocation,
        "market_context": market_context_summary,
        "tactical_insights": tactical_insights,
        "priority_actions": priority_actions,
        "warnings": warnings,
        "disclaimer": DISCLAIMER,

        # Backwards-compatibility mappings for existing components & tests
        "generated_at": today.isoformat(),
        "assumptions": {
            "inflation_rate": inflation_rate,
            "safe_withdrawal_rate": safe_withdrawal_rate,
            "expected_annual_return": expected_return,
        },
        "financial_summary": financial_summary,
        "emergency_fund_recommendation": emergency_fund_recommendation,
        "debt_recommendation": debt_recommendation,
        "retirement_recommendation": retirement_recommendation,
        "investment_allocation": investment_allocation,
        "goal_recommendations": goal_recommendations,
        "goal_summary": goal_aggregate,
        "financial_health_score": {
            **asdict(health_result),
        },
        "funding_gap_analysis": {
            "total_required_monthly_investment": total_required_monthly,
            "available_monthly_surplus": round(monthly_investable, 2),
            "funding_gap": funding_gap,
            "is_fully_funded": funding_gap <= 0,
        },
        "positive_insights": positive_insights,
    }


def _build_priority_actions(
    *, surplus_result, ef_result, dti_result, high_interest_debt_present, retirement_result, goal_results, funding_gap
) -> list[dict]:
    actions = []
    rank = 1

    if surplus_result.monthly_surplus <= 0:
        actions.append({
            "priority": "Critical",
            "rank": rank,
            "title": "Fix negative or zero monthly surplus",
            "explanation": "Your expenses and EMIs currently consume your entire income, leaving nothing to save or invest.",
            "recommended_action": "Reduce discretionary lifestyle expenses or increase income before pursuing any investment goals.",
        })
        rank += 1
        return actions  # nothing else is actionable until this is fixed

    if dti_result.classification == "Dangerous":
        actions.append({
            "priority": "Critical",
            "rank": rank,
            "title": "Bring debt-to-income ratio under control",
            "explanation": f"Your debt-to-income ratio of {dti_result.debt_to_income_ratio}% is in the dangerous range.",
            "recommended_action": "Prioritize paying down EMI obligations before increasing investments or taking on new debt.",
        })
        rank += 1

    if high_interest_debt_present:
        actions.append({
            "priority": "High",
            "rank": rank,
            "title": "Pay off high-interest debt",
            "explanation": "Credit card or other high-interest debt typically costs more than most investments earn.",
            "recommended_action": "Direct extra surplus toward clearing high-interest balances before increasing equity exposure.",
        })
        rank += 1

    if not ef_result.is_adequate:
        priority = "High" if dti_result.classification in ("Excellent", "Good") else "Critical"
        actions.append({
            "priority": priority,
            "rank": rank,
            "title": "Build your emergency fund",
            "explanation": f"You have a gap of ₹{ef_result.emergency_fund_gap:,.0f} against your recommended emergency fund target.",
            "recommended_action": "Direct a portion of your monthly surplus into a liquid, low-risk instrument until the gap is closed.",
        })
        rank += 1

    actions.append({
        "priority": "Medium",
        "rank": rank,
        "title": "Review insurance and financial protection",
        "explanation": "Adequate health and term life insurance protects your plan from being derailed by unexpected events.",
        "recommended_action": "Ensure you have adequate health insurance and, if you have dependents, term life insurance coverage.",
    })
    rank += 1

    actions.append({
        "priority": "High" if retirement_result.retirement_readiness_percentage < 50 else "Medium",
        "rank": rank,
        "title": "Invest toward retirement",
        "explanation": f"You are currently at {retirement_result.retirement_readiness_percentage}% of your retirement readiness target.",
        "recommended_action": f"Invest approximately ₹{retirement_result.monthly_sip_required:,.0f} per month toward retirement-oriented instruments.",
    })
    rank += 1

    for g in sorted(goal_results, key=lambda x: {"high": 0, "medium": 1, "low": 2}[x.priority]):
        priority_label = {"high": "High", "medium": "Medium", "low": "Low"}[g.priority]
        actions.append({
            "priority": priority_label,
            "rank": rank,
            "title": f"Invest toward goal: {g.name}",
            "explanation": f"Reaching your inflation-adjusted target of ₹{g.inflation_adjusted_target:,.0f} in {g.years_remaining} years.",
            "recommended_action": f"Invest approximately ₹{g.required_monthly_sip:,.0f} per month toward this goal.",
        })
        rank += 1

    if funding_gap > 0:
        actions.append({
            "priority": "High",
            "rank": rank,
            "title": "Address your funding shortfall",
            "explanation": f"Your goals together require about ₹{funding_gap:,.0f} more per month than your current surplus.",
            "recommended_action": "Consider increasing income, reducing expenses, delaying lower-priority goals, or adjusting targets.",
        })
        rank += 1
    else:
        actions.append({
            "priority": "Low",
            "rank": rank,
            "title": "Additional wealth creation",
            "explanation": "Your surplus fully funds your current priorities, with room to spare.",
            "recommended_action": "Consider directing any remaining surplus toward diversified long-term wealth creation.",
        })
        rank += 1

    return actions


def _build_warnings(surplus_result, ef_result, dti_result, high_interest_debt_present, funding_gap) -> list[str]:
    warnings = []
    if surplus_result.monthly_surplus <= 0:
        warnings.append("Your monthly surplus is zero or negative — expenses and EMIs currently equal or exceed your income. No aggressive investments are recommended until this is resolved.")
    if dti_result.classification == "Dangerous":
        warnings.append("Debt-to-income ratio is above 50%, which is considered dangerous. Aggressive investing is not recommended until debt is reduced.")
    if high_interest_debt_present:
        warnings.append("High-interest debt (e.g. credit card debt) is present. This typically costs more than most investments earn and should be prioritized.")
    if not ef_result.is_adequate and ef_result.emergency_fund_gap > 0:
        warnings.append("Emergency fund is below the recommended target. Consider building this before taking on additional investment risk.")
    if funding_gap > 0:
        warnings.append(f"Your combined goals require about ₹{funding_gap:,.0f} more per month than you currently have available. Not all goals can be fully funded at the current pace.")
    warnings.append("All expected returns are assumptions, not guarantees. No investment is risk-free, and past performance does not predict future results.")
    return warnings


def _build_positive_insights(savings_rate, ef_result, dti_result, retirement_result) -> list[str]:
    insights = []
    if savings_rate >= 20:
        insights.append(f"Your savings rate of {savings_rate}% is strong and well above the commonly recommended 20% benchmark.")
    if ef_result.is_adequate:
        insights.append("Your emergency fund meets or exceeds the recommended target — a strong financial safety net.")
    if dti_result.classification in ("Excellent", "Good"):
        insights.append(f"Your debt-to-income ratio of {dti_result.debt_to_income_ratio}% is {dti_result.classification.lower()}, giving you flexibility to invest.")
    if retirement_result.retirement_readiness_percentage >= 75:
        insights.append("You're on a strong trajectory toward your retirement goal based on current savings and investments.")
    if not insights:
        insights.append("There's a clear path forward — follow the priority actions below to steadily improve your financial position.")
    return insights
