"""
market_intelligence.py

FastAPI router exposing Market Intelligence, Market News, Sector Analytics,
Sentiment Trends, Portfolio News Impact, and Cache Refresh endpoints.
"""

from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.core.security import get_current_user, get_optional_current_user
from app.database.session import get_db
from app.models.user import User
from app.models.plan import FinancialPlan
from app.services.market_intelligence import (
    market_context_engine,
    news_service,
    sector_analyzer,
    market_data_service,
    market_cache,
    CATEGORIES,
    SECTORS,
)

router = APIRouter(prefix="/api/market-intelligence", tags=["market-intelligence"])


@router.get("/overview")
async def get_market_overview():
    """
    Returns aggregated live market intelligence: sentiment, regime, risk level,
    macroeconomic indicators, index levels, sector momentum, and top news.
    """
    context = await market_context_engine.get_market_context(use_cache=True)
    return context


@router.get("/news")
async def get_market_news_feed(
    category: Optional[str] = Query(None, description="Filter by news category"),
    sector: Optional[str] = Query(None, description="Filter by industry sector"),
    sentiment: Optional[str] = Query(None, description="Filter by sentiment label"),
    search: Optional[str] = Query(None, description="Text search in headline and summary"),
    importance_min: Optional[int] = Query(None, description="Minimum importance score (0-100)"),
    limit: int = Query(30, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """
    Fetches market news feed with multi-criteria filtering, search, and pagination.
    """
    all_articles = await news_service.fetch_and_process_news(limit=50, use_cache=True)

    filtered = all_articles

    if category and category.lower() != "all":
        filtered = [a for a in filtered if a.get("category", "").lower() == category.lower()]

    if sector and sector.lower() != "all":
        filtered = [
            a for a in filtered
            if (a.get("sector") and a["sector"].lower() == sector.lower())
            or (a.get("related_sector") and a["related_sector"].lower() == sector.lower())
        ]

    if sentiment and sentiment.lower() != "all":
        filtered = [a for a in filtered if a.get("sentiment", "").lower() == sentiment.lower()]

    if importance_min is not None:
        filtered = [a for a in filtered if a.get("importance_score", 0) >= importance_min]

    if search:
        s_lower = search.lower().strip()
        filtered = [
            a for a in filtered
            if s_lower in a.get("headline", "").lower()
            or s_lower in a.get("summary", "").lower()
            or any(s_lower in inst.lower() for inst in a.get("related_instruments", []))
        ]

    total_count = len(filtered)
    paginated = filtered[offset : offset + limit]

    return {
        "total": total_count,
        "offset": offset,
        "limit": limit,
        "articles": paginated,
        "available_categories": CATEGORIES,
        "available_sectors": SECTORS,
    }


@router.get("/personalized")
async def get_personalized_news(
    limit: int = Query(15, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Returns prioritized news personalized to the logged-in user's portfolio,
    strategic asset allocation, and risk profile.
    """
    user_investments = list(current_user.investments or [])
    if current_user.current_emergency_fund:
        user_investments.append({"category": "emergency_fund", "amount": current_user.current_emergency_fund})

    latest_plan = (
        db.query(FinancialPlan)
        .filter(FinancialPlan.user_id == current_user.id)
        .order_by(FinancialPlan.created_at.desc())
        .first()
    )

    strategic_allocation = {}
    risk_tolerance = "moderate"
    if latest_plan and latest_plan.result:
        strategic_allocation = latest_plan.result.get("strategic_allocation") or latest_plan.result.get("investment_allocation", {})
        risk_tolerance = strategic_allocation.get("risk_tolerance", "moderate")

    news_items = await news_service.get_personalized_news(
        user_investments=user_investments,
        strategic_allocation=strategic_allocation,
        risk_tolerance=risk_tolerance,
        limit=limit,
    )

    return {
        "user_id": current_user.id,
        "personalized_articles": news_items,
        "has_custom_holdings": len(user_investments) > 0,
        "detected_risk_profile": risk_tolerance,
    }


@router.get("/sectors")
async def get_sector_sentiment_breakdown():
    """
    Returns sector sentiment analysis and momentum ranking across major Indian sectors.
    """
    articles = await news_service.fetch_and_process_news(limit=40, use_cache=True)
    sectors = sector_analyzer.analyze_sectors(articles)
    return {"sectors": sectors}


@router.get("/sentiment-history")
def get_sentiment_history(
    limit: int = Query(14, ge=5, le=60),
    db: Session = Depends(get_db),
):
    """
    Returns chronological historical sentiment snapshots for timeline charting.
    """
    history = market_data_service.get_sentiment_history(db=db, limit=limit)
    return {"history": history}


@router.get("/portfolio-impact")
async def get_portfolio_news_impact(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Calculates news impact on the user's specific asset classes and holdings.
    Uses strictly non-speculative, educational language.
    """
    user_investments = list(current_user.investments or [])
    if current_user.current_emergency_fund:
        user_investments.append({"category": "emergency_fund", "amount": current_user.current_emergency_fund})

    latest_plan = (
        db.query(FinancialPlan)
        .filter(FinancialPlan.user_id == current_user.id)
        .order_by(FinancialPlan.created_at.desc())
        .first()
    )

    strategic_allocation = {}
    if latest_plan and latest_plan.result:
        strategic_allocation = latest_plan.result.get("strategic_allocation") or latest_plan.result.get("investment_allocation", {})

    articles = await news_service.fetch_and_process_news(limit=40, use_cache=True)
    impacts = news_service.calculate_portfolio_news_impact(
        articles=articles,
        user_investments=user_investments,
        strategic_allocation=strategic_allocation,
    )

    return {
        "user_id": current_user.id,
        "portfolio_impacts": impacts,
    }


@router.post("/refresh")
async def refresh_market_intelligence():
    """
    Clears cache and forces an immediate live refresh of market news and context.
    """
    market_cache.clear()
    refreshed_context = await market_context_engine.get_market_context(use_cache=False)
    return {
        "status": "refreshed",
        "market_regime": refreshed_context.get("market_regime"),
        "overall_sentiment": refreshed_context.get("overall_sentiment"),
        "sentiment_score": refreshed_context.get("sentiment_score"),
        "articles_processed": len(refreshed_context.get("important_news", [])),
    }
