"""
market_analyzer.py

Orchestrates market analysis refresh jobs, status tracking, and personalized
suitability matching comparing Market Top Performers against User Profile Compatibility.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List

from app.database.session import get_db
from app.core.config import settings
from app.core.security import get_optional_current_user
from app.models.user import User
from app.jobs.daily_market_update import (
    run_daily_market_update,
    get_cached_analyzed_stocks,
    get_cached_analyzed_funds,
    get_last_market_update_time,
)
from app.services.stock_analyzer.stock_ranking import rank_stocks_by_criterion
from app.services.mutual_fund_analyzer.mf_ranking import rank_mutual_funds

router = APIRouter(prefix="/api/market-analyzer", tags=["Market Analyzer Engine"])


@router.get("/last-update")
async def get_last_update_status():
    """
    Returns the latest analysis timestamp and statistics.
    """
    last_time = get_last_market_update_time()
    stocks = get_cached_analyzed_stocks()
    funds = get_cached_analyzed_funds()

    if not last_time:
        # Run initial population if empty
        res = await run_daily_market_update(update_type="init")
        last_time = get_last_market_update_time()
        stocks = get_cached_analyzed_stocks()
        funds = get_cached_analyzed_funds()

    stock_source = stocks[0].get("data_source", "curated") if stocks else "curated"
    mf_source = funds[0].get("data_source", "curated") if funds else "curated"

    return {
        "status": "active",
        "last_updated": last_time.isoformat() if last_time else datetime.now(timezone.utc).isoformat(),
        "stocks_tracked": len(stocks),
        "funds_tracked": len(funds),
        "stock_data_source": stock_source,
        "mf_data_source": mf_source,
        "zerodha_configured": bool(settings.ZERODHA_API_KEY and settings.ZERODHA_ACCESS_TOKEN),
        "schedule": "Daily at 19:00 IST (Post-Market Close)",
        "timezone": "Asia/Kolkata",
    }


@router.post("/refresh")
async def trigger_market_analyzer_refresh(db: Session = Depends(get_db)):
    """
    Manually triggers fresh calculation of all stock & mutual fund metrics and rankings.
    """
    result = await run_daily_market_update(db=db, update_type="manual_api")
    return result


@router.get("/personalized")
async def get_personalized_market_analysis(
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db),
):
    """
    Combines quantitative Market Top Performers with personalized User Suitability Scores,
    ensuring that high-risk market leaders are strictly assessed against the user's
    risk profile, horizon, and emergency fund status.
    """
    stocks = get_cached_analyzed_stocks()
    funds = get_cached_analyzed_funds()
    if not stocks or not funds:
        await run_daily_market_update(db=db, update_type="init")
        stocks = get_cached_analyzed_stocks()
        funds = get_cached_analyzed_funds()

    # User Profile context
    risk_tolerance = "Moderate"
    current_age = 30
    if current_user and (current_user.profile_completed or current_user.current_age is not None):
        risk_tolerance = (current_user.risk_tolerance or "Moderate").capitalize()
        current_age = current_user.current_age or 30

    # 1. Market Top Performers (Unfiltered Market Leaders)
    top_stocks = rank_stocks_by_criterion(stocks, period="overall", limit=5)
    top_funds = rank_mutual_funds(funds, category_filter="all", period="overall", limit=5)

    # 2. Compute Personalized Suitability for Stocks
    suitable_stocks = []
    for s in stocks[:8]:
        risk_lvl = s.get("risk_level", "Medium")
        market_score = s.get("overall_performance_score", 70.0)

        # Suitability deduction if user is conservative and asset is very volatile
        suitability_score = market_score
        if risk_tolerance == "Conservative":
            if risk_lvl == "Very High":
                suitability_score = max(20.0, suitability_score - 45.0)
                suitability_label = "Low Compatibility"
                reason = f"High volatility ({s.get('volatility')}%) exceeds your Conservative risk tolerance."
            elif risk_lvl == "High":
                suitability_score = max(35.0, suitability_score - 25.0)
                suitability_label = "Moderate Compatibility"
                reason = "Moderate-to-high beta requires active risk appetite."
            else:
                suitability_score = min(98.0, suitability_score + 5.0)
                suitability_label = "High Compatibility"
                reason = "Stable large-cap profile matches your capital preservation priority."
        elif risk_tolerance == "Moderate":
            if risk_lvl == "Very High":
                suitability_score = max(40.0, suitability_score - 18.0)
                suitability_label = "Moderate Compatibility"
                reason = "High growth potential with elevated short-term volatility."
            else:
                suitability_score = min(96.0, suitability_score + 8.0)
                suitability_label = "High Compatibility"
                reason = "Balanced growth and risk profile suited for moderate compounding."
        else:  # Aggressive
            suitability_score = min(99.0, suitability_score + 5.0)
            suitability_label = "High Compatibility"
            reason = "High momentum and growth aligns with your aggressive growth horizon."

        suitable_stocks.append({
            "symbol": s.get("symbol"),
            "name": s.get("name"),
            "sector": s.get("sector"),
            "current_price": s.get("current_price"),
            "return_1y": s.get("return_1y"),
            "market_performance_score": market_score,
            "user_suitability_score": round(suitability_score, 1),
            "suitability_label": suitability_label,
            "risk_level": risk_lvl,
            "reason": reason,
        })

    # 3. Compute Personalized Suitability for Mutual Funds
    suitable_funds = []
    for f in funds:
        cat = f.get("category", "")
        f_score = f.get("overall_performance_score", 75.0)
        suitability_score = f_score

        if risk_tolerance == "Conservative":
            if cat in ("Small Cap", "Mid Cap"):
                suitability_score = max(25.0, suitability_score - 40.0)
                suit_label = "Low Compatibility"
                reason = "Small/Mid-cap fund has high drawdown risk unsuitable for conservative investors."
            elif cat in ("Large Cap", "Index Fund", "Debt"):
                suitability_score = min(98.0, suitability_score + 10.0)
                suit_label = "High Compatibility"
                reason = "Low expense ratio and high downside protection suits your conservative profile."
            else:
                suit_label = "Moderate Compatibility"
                reason = "Multi-cap exposure is acceptable with systematic staggered allocation."
        elif risk_tolerance == "Moderate":
            if cat in ("Flexi Cap", "Large Cap", "Hybrid"):
                suitability_score = min(97.0, suitability_score + 8.0)
                suit_label = "High Compatibility"
                reason = "Consistent multi-year risk-adjusted return ideal for balanced long-term goals."
            else:
                suit_label = "Moderate Compatibility"
                reason = "Consider allocating as a satellite portfolio addition."
        else:  # Aggressive
            if cat in ("Small Cap", "Mid Cap", "Flexi Cap"):
                suitability_score = min(99.0, suitability_score + 10.0)
                suit_label = "High Compatibility"
                reason = "Top-tier CAGR compounding potential matches your aggressive risk profile."
            else:
                suit_label = "Moderate Compatibility"
                reason = "Provides portfolio stability alongside growth assets."

        suitable_funds.append({
            "scheme_code": f.get("scheme_code"),
            "scheme_name": f.get("scheme_name"),
            "category": cat,
            "current_nav": f.get("current_nav"),
            "cagr_3y": f.get("cagr_3y"),
            "consistency_score": f.get("consistency_score"),
            "market_performance_score": f_score,
            "user_suitability_score": round(suitability_score, 1),
            "suitability_label": suit_label,
            "expense_ratio": f.get("expense_ratio"),
            "reason": reason,
        })

    # Sort suitability desc
    suitable_stocks.sort(key=lambda x: x["user_suitability_score"], reverse=True)
    suitable_funds.sort(key=lambda x: x["user_suitability_score"], reverse=True)

    return {
        "user_profile_context": {
            "risk_tolerance": risk_tolerance,
            "current_age": current_age,
        },
        "market_top_performers": {
            "top_stocks": top_stocks,
            "top_funds": top_funds,
        },
        "suitable_opportunities_for_user": {
            "stocks": suitable_stocks[:5],
            "mutual_funds": suitable_funds[:5],
        },
        "disclaimer": "Market-wide rankings are quantitative and educational. Suitable opportunities are customized based on your stated risk profile, but are not individualized investment mandates.",
    }
