"""
ai_explainer.py

Turns an already-computed, deterministic financial plan (a dict produced by
recommendation_engine.generate_financial_plan) into a beginner-friendly
natural-language explanation.

Hard rule: the LLM is given the plan's numbers as read-only context and is
explicitly instructed never to invent or alter them. If no API key is
configured, a rule-based explanation is generated instead so the feature
degrades gracefully rather than failing.
"""

import json

from app.core.config import settings

SYSTEM_PROMPT = """You are InvestWise AI Advisor, a friendly, highly knowledgeable financial literacy assistant for the InvestWise AI app.

You will be given a JSON object containing a complete financial plan along with current live market intelligence and macroeconomic context.
Every number in that JSON has already been computed by a deterministic financial engine and is correct.

Your ONLY job is to explain these numbers in simple, beginner-friendly language while adhering to these CRITICAL principles:
1. STRICT SEPARATION OF STRATEGIC PLAN AND TACTICAL CONTEXT:
   - The LONG-TERM FINANCIAL PLAN is fundamental: based on age, income, expenses, savings, emergency fund, debt, dependents, financial goals, retirement horizon, and risk tolerance.
   - CURRENT MARKET CONTEXT (news, sentiment, inflation, interest rates) is a SECONDARY TACTICAL LAYER ONLY.
   - NEVER suggest that short-term news or market dips should alter the strategic asset allocation or derail long-term goals.
2. ANTI-PANIC & ANTI-SPECULATION:
   - NEVER say "Sell everything because the market is negative" or "Market is bullish, invest all your money in equity".
   - Instead, reinforce that systematic investing (SIPs) and rupee-cost averaging are specifically designed to navigate varied market cycles.
   - Do NOT recommend individual stocks or predict guaranteed returns.
3. Structure your explanation with these clear sections:
   - ## Long-Term Financial Position
   - ## Strategic Asset Allocation & Goals
   - ## Current Market Context & Tactical Insights
   - ## Strengths & Health Score
   - ## Top Priority Actions
   - ## Important Warnings & Discipline
4. Keep the tone reassuring, disciplined, and educational.
5. End with a short reminder that this is educational information, not personalized advice from a licensed advisor.
"""


def _rule_based_explanation(plan: dict) -> str:
    """Deterministic fallback used when no LLM is configured."""
    fs = plan.get("financial_summary", {})
    hs = plan.get("financial_health_score", {})
    ef = plan.get("emergency_fund_recommendation", {})
    rr = plan.get("retirement_recommendation", {})
    alloc = plan.get("investment_allocation") or plan.get("strategic_allocation", {})
    actions = plan.get("priority_actions", [])[:5]
    warnings = plan.get("warnings", [])
    mc = plan.get("market_context", {})
    tactical = plan.get("tactical_insights", [])

    lines = []
    lines.append("## Long-Term Financial Position")
    lines.append(
        f"Each month you bring in about ₹{fs.get('total_monthly_income', 0):,.0f} and spend "
        f"₹{fs.get('total_monthly_expenses', 0):,.0f} on expenses plus ₹{fs.get('total_monthly_emi', 0):,.0f} "
        f"on EMIs, leaving a surplus of ₹{fs.get('monthly_surplus', 0):,.0f} "
        f"(a savings rate of {fs.get('savings_rate', 0)}%)."
    )

    lines.append("\n## Strategic Asset Allocation & Goals")
    pct = alloc.get("percentages", {})
    lines.append(
        f"Based on your fundamental profile ({alloc.get('risk_tolerance', 'moderate')} risk profile, age, and retirement timeline), "
        f"your strategic target is {pct.get('equity', 0)}% equity, {pct.get('debt', 0)}% debt, {pct.get('gold', 0)}% gold, "
        f"and {pct.get('cash', 0)}% cash. This allocation is built for long-term compounding and is protected from daily news fluctuations."
    )

    lines.append("\n## Current Market Context & Tactical Insights")
    sentiment = mc.get("sentiment", "Cautiously Positive")
    risk_level = mc.get("risk_level", "Medium")
    lines.append(f"- **Overall Market Sentiment**: {sentiment} (Risk Level: {risk_level})")
    pos_factors = mc.get("positive_factors", [])
    if pos_factors:
        lines.append(f"- **Positive Macro Drivers**: {', '.join(pos_factors[:2])}")
    neg_factors = mc.get("negative_factors", [])
    if neg_factors:
        lines.append(f"- **Key Watchpoints**: {', '.join(neg_factors[:2])}")

    for t in tactical[:2]:
        lines.append(f"- **Tactical Approach ({t.get('title', '')})**: {t.get('recommendation', '')}")

    lines.append("\n## Strengths")
    for s in hs.get("strengths", ["Keep building consistent financial habits."]):
        lines.append(f"- {s}")

    lines.append("\n## Weaknesses")
    for w in hs.get("weaknesses", ["No major weaknesses were flagged in this plan."]):
        lines.append(f"- {w}")

    lines.append("\n## Top Priority Actions")
    for a in actions:
        lines.append(f"- **{a['title']}** ({a['priority']}): {a['recommended_action']}")

    lines.append("\n## Retirement Plan")
    lines.append(
        f"You have about {rr.get('years_remaining', 0)} years until retirement. To reach your target corpus of "
        f"₹{rr.get('retirement_corpus_target', 0):,.0f}, investing around ₹{rr.get('monthly_sip_required', 0):,.0f} "
        f"per month is suggested, putting you at roughly {rr.get('retirement_readiness_percentage', 0)}% "
        f"readiness on your current trajectory."
    )

    lines.append("\n## Important Warnings & Discipline")
    for w in warnings:
        lines.append(f"- {w}")

    lines.append(
        "\n*This explanation is educational information generated from your inputs, not personalized "
        "advice from a licensed financial advisor. Market context is for informational purposes only.*"
    )

    return "\n".join(lines)


def explain_plan(plan: dict) -> dict:
    """
    Returns {"explanation": str, "source": "llm" | "rule_based"}.
    Falls back to a rule-based explanation if no API key is configured or the
    LLM call fails for any reason.
    """
    if not settings.OPENAI_API_KEY:
        return {"explanation": _rule_based_explanation(plan), "source": "rule_based"}

    try:
        from openai import OpenAI

        client = OpenAI(api_key=settings.OPENAI_API_KEY, base_url=settings.OPENAI_BASE_URL)
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Here is the financial plan JSON:\n\n{json.dumps(plan, default=str)}"},
            ],
            temperature=0.4,
            max_tokens=1500,
        )
        text = response.choices[0].message.content
        return {"explanation": text, "source": "llm"}
    except Exception:
        # Never let an AI/API failure break the user's ability to see an explanation.
        return {"explanation": _rule_based_explanation(plan), "source": "rule_based"}
