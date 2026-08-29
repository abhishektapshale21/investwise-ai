"""
asset_allocation.py

Produces a recommended equity / debt / gold / cash split, starting from a
base allocation for the user's stated risk tolerance and then nudging it
based on their actual financial situation (emergency fund adequacy, years to
retirement, dependents, and debt burden). This module never picks individual
securities — only broad asset classes.
"""

from dataclasses import dataclass


BASE_ALLOCATIONS = {
    "conservative": {"equity": 30, "debt": 55, "gold": 10, "cash": 5},
    "moderate": {"equity": 60, "debt": 25, "gold": 10, "cash": 5},
    "aggressive": {"equity": 75, "debt": 15, "gold": 5, "cash": 5},
}


@dataclass
class AllocationResult:
    risk_tolerance: str
    percentages: dict
    monthly_amounts: dict
    adjustments_applied: list


def _normalize(allocation: dict) -> dict:
    """Ensure percentages sum to exactly 100 after adjustments, without negatives."""
    allocation = {k: max(0.0, v) for k, v in allocation.items()}
    total = sum(allocation.values())
    if total <= 0:
        return {"equity": 0, "debt": 0, "gold": 0, "cash": 100}
    return {k: round((v / total) * 100, 2) for k, v in allocation.items()}


def calculate_asset_allocation(
    risk_tolerance: str,
    monthly_investable_amount: float,
    age: int,
    years_until_retirement: int,
    dependents: int,
    debt_to_income_ratio: float,
    emergency_fund_adequate: bool,
) -> AllocationResult:
    allocation = dict(BASE_ALLOCATIONS.get(risk_tolerance, BASE_ALLOCATIONS["moderate"]))
    adjustments = []

    # 1. Insufficient emergency fund -> prioritize liquidity/safety.
    if not emergency_fund_adequate:
        shift = min(20, allocation["equity"] * 0.35)
        allocation["equity"] -= shift
        allocation["cash"] += shift
        adjustments.append(
            "Emergency fund is below target, so equity exposure was reduced in favor of cash "
            "to keep money accessible while the safety net is being built."
        )

    # 2. Retirement within 10 years -> de-risk toward debt instruments.
    if 0 < years_until_retirement <= 10:
        shift = min(15, allocation["equity"] * 0.25)
        allocation["equity"] -= shift
        allocation["debt"] += shift
        adjustments.append(
            "Retirement is less than 10 years away, so equity exposure was gradually reduced "
            "and debt allocation increased to protect the corpus from short-term volatility."
        )

    # 3. High debt-to-income ratio -> pull back from risk assets.
    if debt_to_income_ratio > 50:
        shift = min(15, allocation["equity"] * 0.3)
        allocation["equity"] -= shift
        allocation["debt"] += shift
        adjustments.append(
            "Debt-to-income ratio is in the dangerous range, so risky investment exposure was "
            "reduced — paying down high-interest debt should come first."
        )
    elif debt_to_income_ratio > 35:
        shift = min(8, allocation["equity"] * 0.15)
        allocation["equity"] -= shift
        allocation["debt"] += shift
        adjustments.append(
            "Debt-to-income ratio is high, so equity exposure was trimmed slightly in favor of "
            "more stable debt instruments."
        )

    # 4. Many dependents -> slightly more conservative, favor gold/debt for stability.
    if dependents >= 3:
        shift = min(5, allocation["equity"] * 0.1)
        allocation["equity"] -= shift
        allocation["gold"] += shift
        adjustments.append(
            "With several dependents relying on this income, a small portion of equity was "
            "shifted into gold for additional stability."
        )

    # 5. Very young investor with a long horizon and no adjustments triggered -> lean in slightly.
    if years_until_retirement > 25 and emergency_fund_adequate and debt_to_income_ratio <= 20:
        shift = min(5, allocation["cash"] * 0.5)
        allocation["cash"] -= shift
        allocation["equity"] += shift
        adjustments.append(
            "Long investment horizon with a solid financial foundation allows for slightly "
            "higher equity exposure to maximize long-term compounding."
        )

    percentages = _normalize(allocation)

    monthly_amount = max(0.0, monthly_investable_amount)
    monthly_amounts = {
        k: round((v / 100) * monthly_amount, 2) for k, v in percentages.items()
    }

    return AllocationResult(
        risk_tolerance=risk_tolerance,
        percentages=percentages,
        monthly_amounts=monthly_amounts,
        adjustments_applied=adjustments,
    )
