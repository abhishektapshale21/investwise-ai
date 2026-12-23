"""
stocks.py

FastAPI router for Indian equity stock rankings, individual stock deep-dive analysis,
technicals, fundamentals, historical price series, and sector performance.
"""

import hashlib
from pathlib import Path
import httpx
from fastapi import APIRouter, Depends, Query, HTTPException, Body
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional

from app.core.config import settings
from app.database.session import get_db
from app.jobs.daily_market_update import get_cached_analyzed_stocks, run_daily_market_update
from app.services.stock_analyzer.stock_ranking import rank_stocks_by_criterion
from app.services.stock_analyzer.sector_analysis import analyze_stock_sectors
from app.services.stock_analyzer.technical_analysis import get_technical_summary
from app.services.stock_analyzer.stock_data_provider import get_stock_data_provider
from app.services.market_intelligence.providers.live_rss_provider import LiveRSSMarketNewsProvider
from app.services.market_intelligence.sentiment_analyzer import sentiment_analyzer

router = APIRouter(prefix="/api/stocks", tags=["Stock Analyzer"])


async def _ensure_data():
    stocks = get_cached_analyzed_stocks()
    if not stocks:
        await run_daily_market_update(update_type="on_demand_init")
    return get_cached_analyzed_stocks()


@router.get("/top-5")
async def get_top_5_stocks(
    period: str = Query("overall", description="1d, 1w, 1m, 3m, 6m, 1y, 3y, 5y, overall, risk_adjusted"),
    sector: Optional[str] = Query(None, description="Optional sector filter, e.g. Banking, IT, Auto"),
    limit: int = Query(5, ge=1, le=50),
):
    """
    Returns the Top 5 (or N) best performing stocks based on configurable timeframe
    and multi-factor ranking criteria with rank changes vs previous day.
    """
    stocks = await _ensure_data()
    rankings = rank_stocks_by_criterion(
        stocks_analyzed=stocks,
        period=period,
        sector_filter=sector,
        limit=limit,
    )
    source = stocks[0].get("data_source", "curated") if stocks else "curated"
    return {
        "period": period,
        "sector_filter": sector or "All",
        "data_source": source,
        "count": len(rankings),
        "rankings": rankings,
        "disclaimer": "Past performance does not guarantee future returns. Rankings are generated using historical market data and quantitative metrics for research and educational purposes.",
    }


@router.get("/sectors")
async def get_sector_performance():
    """
    Returns sector performance rankings, constituent stock breadth, and average returns.
    """
    stocks = await _ensure_data()
    sectors = analyze_stock_sectors(stocks)
    return {"sectors": sectors}


def _persist_zerodha_token(access_token: str) -> None:
    settings.ZERODHA_ACCESS_TOKEN = access_token
    env_path = Path("/app/.env")
    if not env_path.exists():
        env_path = Path(__file__).resolve().parents[2] / ".env"
    if env_path.exists():
        lines = env_path.read_text(encoding="utf-8").splitlines()
        updated = []
        found = False
        for line in lines:
            if line.startswith("ZERODHA_ACCESS_TOKEN="):
                updated.append(f"ZERODHA_ACCESS_TOKEN={access_token}")
                found = True
            else:
                updated.append(line)
        if not found:
            updated.append(f"ZERODHA_ACCESS_TOKEN={access_token}")
        env_path.write_text("\n".join(updated) + "\n", encoding="utf-8")


async def _exchange_zerodha_request_token(request_token: str) -> Dict[str, Any]:
    if not settings.ZERODHA_API_KEY or not settings.ZERODHA_API_SECRET:
        raise HTTPException(status_code=400, detail="ZERODHA_API_KEY and ZERODHA_API_SECRET must be set in backend/.env.")

    checksum_raw = f"{settings.ZERODHA_API_KEY}{request_token}{settings.ZERODHA_API_SECRET}"
    checksum = hashlib.sha256(checksum_raw.encode("utf-8")).hexdigest()

    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.post(
            "https://api.kite.trade/session/token",
            data={
                "api_key": settings.ZERODHA_API_KEY,
                "request_token": request_token,
                "checksum": checksum,
            },
            headers={"X-Kite-Version": "3"},
        )

    payload = resp.json()
    if resp.status_code != 200 or payload.get("status") != "success":
        raise HTTPException(status_code=400, detail=payload.get("message") or "Failed to exchange Kite request_token.")

    access_token = (payload.get("data") or {}).get("access_token")
    if not access_token:
        raise HTTPException(status_code=400, detail="Kite session response did not contain access_token.")

    _persist_zerodha_token(access_token)
    refresh_res = await run_daily_market_update(update_type="zerodha_login")
    return {
        "status": "connected",
        "user_id": (payload.get("data") or {}).get("user_id"),
        "stock_data_refresh": refresh_res,
    }


@router.get("/zerodha/login-url")
async def get_zerodha_login_url():
    """
    Returns the Zerodha Kite Connect OAuth login URL for generating a daily request_token.
    """
    if not settings.ZERODHA_API_KEY:
        raise HTTPException(status_code=400, detail="ZERODHA_API_KEY is not configured.")
    return {
        "login_url": f"https://kite.zerodha.com/connect/login?v=3&api_key={settings.ZERODHA_API_KEY}",
        "note": "After logging in, Kite redirects with ?request_token=...; pass it to GET /api/stocks/zerodha/callback or POST /api/stocks/zerodha/session.",
    }


@router.get("/zerodha/callback")
async def zerodha_oauth_callback(request_token: str = Query(..., description="request_token from Kite login redirect")):
    """
    Kite Connect OAuth callback: exchanges request_token for a daily access_token and refreshes live stocks.
    """
    return await _exchange_zerodha_request_token(request_token)


@router.post("/zerodha/session")
async def exchange_zerodha_session(request_token: str = Body(..., embed=True)):
    """
    Exchanges a Kite Connect request_token for an access_token and refreshes live stocks.
    """
    return await _exchange_zerodha_request_token(request_token)


@router.get("/{symbol}/analysis")
async def get_stock_analysis(symbol: str):
    """
    Returns comprehensive multi-factor deep dive for a stock: fundamentals, technicals,
    returns, risk evaluation, and composite score.
    """
    stocks = await _ensure_data()
    s_upper = symbol.upper().strip()
    match = next((s for s in stocks if s["symbol"] == s_upper), None)

    if not match:
        provider = get_stock_data_provider()
        quote = await provider.get_quote(s_upper)
        if not quote:
            raise HTTPException(status_code=404, detail=f"Stock symbol '{symbol}' not found.")
        match = quote

    closes = [p["close"] for p in match.get("history", [])]
    technicals = get_technical_summary(closes)

    return {
        "symbol": match.get("symbol"),
        "name": match.get("name"),
        "exchange": match.get("exchange", "NSE"),
        "sector": match.get("sector"),
        "industry": match.get("industry"),
        "market_cap_category": match.get("market_cap_category"),
        "market_cap_cr": match.get("market_cap_cr"),
        "current_price": match.get("current_price"),
        "previous_close": match.get("previous_close"),
        "week_52_high": match.get("week_52_high"),
        "week_52_low": match.get("week_52_low"),
        "returns": {
            "return_1d": match.get("return_1d"),
            "return_1w": match.get("return_1w"),
            "return_1m": match.get("return_1m"),
            "return_3m": match.get("return_3m"),
            "return_6m": match.get("return_6m"),
            "return_1y": match.get("return_1y"),
            "cagr_3y": match.get("cagr_3y"),
            "cagr_5y": match.get("cagr_5y"),
        },
        "scores": {
            "overall_performance_score": match.get("overall_performance_score", 75.0),
            "momentum_score": match.get("momentum_score", 70.0),
            "fundamental_score": match.get("fundamental_score", 72.0),
            "risk_score": match.get("risk_score", 45.0),
            "risk_level": match.get("risk_level", "Medium"),
        },
        "fundamentals": {
            "pe_ratio": match.get("pe_ratio"),
            "pb_ratio": match.get("pb_ratio"),
            "eps": match.get("eps"),
            "roe_pct": match.get("roe_pct"),
            "roce_pct": match.get("roce_pct"),
            "debt_to_equity": match.get("debt_to_equity"),
            "revenue_growth_pct": match.get("revenue_growth_pct"),
            "profit_growth_pct": match.get("profit_growth_pct"),
            "dividend_yield_pct": match.get("dividend_yield_pct"),
            "strengths": match.get("strengths", []),
            "watchpoints": match.get("watchpoints", []),
        },
        "technicals": technicals,
        "risk_metrics": {
            "volatility_annualized": match.get("volatility"),
            "max_drawdown_pct": match.get("max_drawdown"),
            "sharpe_ratio": match.get("sharpe_ratio"),
            "beta": match.get("beta", 1.0),
            "suitable_risk_profiles": match.get("suitable_risk_profiles", ["Moderate", "Aggressive"]),
        },
        "market_sentiment": match.get("sentiment_label", "Positive"),
    }


@router.get("/{symbol}/history")
async def get_stock_history(symbol: str, days: int = Query(365, ge=7, le=1825)):
    """
    Returns historical daily OHLCV series for charting.
    """
    provider = get_stock_data_provider()
    history = await provider.get_stock_history(symbol.upper().strip(), days=days)
    if not history:
        raise HTTPException(status_code=404, detail=f"No price history found for '{symbol}'.")
    return {"symbol": symbol.upper(), "data_points": len(history), "history": history}


@router.get("/{symbol}/news")
async def get_stock_news(symbol: str):
    """
    Returns live financial news articles and sentiment factors for this stock.
    """
    s_upper = symbol.upper().strip()
    rss_provider = LiveRSSMarketNewsProvider()
    raw_articles = await rss_provider.fetch_query_news(f"{s_upper} share price NSE India", limit=6)

    articles = []
    sentiments = []
    for raw in raw_articles:
        s_res = sentiment_analyzer.analyze_article_text(raw.get("headline", ""), raw.get("summary", ""))
        score = s_res.get("sentiment_score", 0.0)
        sentiments.append(score)
        articles.append({
            "headline": raw.get("headline", ""),
            "source": raw.get("source", "Market Wire"),
            "url": raw.get("url", ""),
            "published_at": raw.get("published_at", ""),
            "sentiment": s_res.get("sentiment_label", "Neutral"),
            "sentiment_score": score,
            "importance_score": 75,
            "summary": raw.get("summary", ""),
        })

    if not articles:
        articles = [
            {
                "headline": f"{s_upper} tracks broader NSE sector momentum amid institutional flows",
                "source": "Market Wire",
                "published_at": "Today",
                "sentiment": "Neutral",
                "sentiment_score": 0.1,
                "importance_score": 65,
                "summary": f"Live feed fallback summary for {s_upper}.",
            }
        ]
        avg_score = 0.1
    else:
        avg_score = sum(sentiments) / len(sentiments)

    mood = "Positive" if avg_score >= 0.15 else ("Cautious" if avg_score <= -0.15 else "Neutral")
    return {
        "symbol": s_upper,
        "data_source": "live_rss" if raw_articles else "fallback",
        "market_sentiment": mood,
        "positive_factors": [
            f"Live coverage and institutional tracking for {s_upper}",
            "Sector structural tailwinds and earnings visibility",
        ],
        "risk_factors": [
            "Sensitivity to broader macroeconomic rate cycles",
            "Short-term market volatility",
        ],
        "articles": articles,
        "disclaimer": "News and sentiment analysis are for contextual research only and do not guarantee future stock performance.",
    }
