"""
daily_market_update.py

Automated quantitative analysis runner for Indian stocks and mutual funds.
Fetches live equity prices, fundamentals, and AMFI NAVs, calculates multi-period
returns, risk metrics, composite performance & consistency scores, and refreshes
in-memory caches and model accuracy tracking without storing ephemeral live market
series in the relational database.
"""

import time
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from app.services.stock_analyzer.stock_data_provider import get_stock_data_provider
from app.services.stock_analyzer.stock_performance import compute_stock_returns_from_history
from app.services.stock_analyzer.fundamental_analysis import evaluate_fundamental_strength
from app.services.stock_analyzer.risk_analysis import evaluate_stock_risk
from app.services.stock_analyzer.stock_scoring import calculate_stock_performance_score
from app.services.stock_analyzer.stock_ranking import rank_stocks_by_criterion

from app.services.mutual_fund_analyzer.mf_data_provider import get_mutual_fund_provider
from app.services.mutual_fund_analyzer.nav_service import calculate_nav_returns
from app.services.mutual_fund_analyzer.mf_risk_analysis import (
    calculate_nav_volatility,
    calculate_nav_max_drawdown,
    calculate_mf_sharpe,
)
from app.services.mutual_fund_analyzer.mf_scoring import calculate_mf_consistency_score
from app.services.mutual_fund_analyzer.mf_ranking import rank_mutual_funds

logger = logging.getLogger("investwise.daily_market_update")


# In-memory cache for fast, seamless reading
_cached_analyzed_stocks: List[Dict[str, Any]] = []
_cached_analyzed_funds: List[Dict[str, Any]] = []
_last_market_update_time: Optional[datetime] = None


async def run_daily_market_update(db: Optional[Session] = None, update_type: str = "daily_scheduled") -> Dict[str, Any]:
    """
    Executes the end-to-end live quantitative analysis pipeline across Indian equities and mutual funds.
    """
    global _cached_analyzed_stocks, _cached_analyzed_funds, _last_market_update_time

    start_time = time.time()
    logger.info(f"Starting market performance update (type: {update_type})...")

    try:
        stock_provider = get_stock_data_provider()
        mf_provider = get_mutual_fund_provider()

        # ----------------------------------------------------
        # 1. PROCESS EQUITIES (STOCKS)
        # ----------------------------------------------------
        raw_stocks = await stock_provider.get_all_stocks()
        analyzed_stocks: List[Dict[str, Any]] = []

        for s_data in raw_stocks:
            sym = s_data["symbol"]
            history = await stock_provider.get_stock_history(sym, days=365)
            returns = compute_stock_returns_from_history(history)
            fundamentals = await stock_provider.get_stock_fundamentals(sym) or {}
            fund_eval = evaluate_fundamental_strength(fundamentals)
            risk_eval = evaluate_stock_risk(
                volatility=returns["volatility"],
                max_drawdown=returns["max_drawdown"],
                beta=s_data.get("beta", 1.0),
                market_cap_category=s_data.get("market_cap_category", "Large Cap"),
            )
            score_data = calculate_stock_performance_score(
                returns=returns,
                fundamental_score=fund_eval["fundamental_score"],
                sentiment_score=0.35,
                sector_strength_score=68.0,
            )

            stock_record = {
                **s_data,
                **returns,
                **fund_eval,
                **risk_eval,
                **score_data,
                "history": history,
            }
            analyzed_stocks.append(stock_record)

        # ----------------------------------------------------
        # 2. PROCESS MUTUAL FUNDS
        # ----------------------------------------------------
        raw_funds = await mf_provider.get_all_funds()
        analyzed_funds: List[Dict[str, Any]] = []

        for f_data in raw_funds:
            code = f_data["scheme_code"]
            nav_history = await mf_provider.get_nav_history(code, days=365)
            returns = calculate_nav_returns(
                nav_history,
                expected_3y=f_data.get("expected_cagr_3y", 18.0),
                expected_5y=f_data.get("expected_cagr_5y", 16.5),
            )
            navs = [item["nav"] for item in nav_history]
            vol = calculate_nav_volatility(navs) if navs else f_data.get("volatility", 12.0)
            mdd = calculate_nav_max_drawdown(navs) if navs else f_data.get("max_drawdown", 14.0)
            sharpe = calculate_mf_sharpe(returns["return_1y"], vol)

            combined_fund = {
                **f_data,
                **returns,
                "volatility": vol,
                "max_drawdown": mdd,
                "sharpe_ratio": sharpe,
                "alpha": f_data.get("alpha", 2.0),
                "beta": f_data.get("beta", 0.95),
            }
            consistency_data = calculate_mf_consistency_score(combined_fund)
            combined_fund.update(consistency_data)
            combined_fund["nav_history"] = nav_history
            analyzed_funds.append(combined_fund)

        # Update In-Memory Cache
        _cached_analyzed_stocks = analyzed_stocks
        _cached_analyzed_funds = analyzed_funds
        _last_market_update_time = datetime.now(timezone.utc)

        # ----------------------------------------------------
        # 3. RECORD TOP 5 PREDICTIONS & EVALUATE MATURE PREDICTIONS
        # ----------------------------------------------------
        try:
            from app.services.metrics_service import metrics_service
            top_5_stocks = rank_stocks_by_criterion(analyzed_stocks, period="overall", limit=5)
            for st in top_5_stocks:
                metrics_service.record_prediction(
                    db=db,
                    model_name="stock_ranking",
                    entity_type="stock",
                    entity_id=st["symbol"],
                    entity_name=st["name"],
                    predicted_rank=st["rank"],
                    predicted_score=st["overall_performance_score"],
                    predicted_class="outperform",
                    predicted_return=st.get("return_1m", 15.0),
                    initial_price=st["current_price"],
                    initial_benchmark_val=24500.0,
                    evaluation_horizon_days=30,
                    model_version="v1.0-multi-factor",
                )

            top_5_funds = rank_mutual_funds(analyzed_funds, category_filter="all", period="overall", limit=5)
            for fn in top_5_funds:
                metrics_service.record_prediction(
                    db=db,
                    model_name="mutual_fund_ranking",
                    entity_type="mutual_fund",
                    entity_id=fn["scheme_code"],
                    entity_name=fn["scheme_name"],
                    predicted_rank=fn["rank"],
                    predicted_score=fn["consistency_score"],
                    predicted_class="outperform",
                    predicted_return=fn.get("cagr_3y", 18.0),
                    initial_price=fn["current_nav"],
                    initial_benchmark_val=100.0,
                    evaluation_horizon_days=90,
                    model_version="v1.0-consistency-score",
                )

            metrics_service.evaluate_mature_predictions(db)
        except Exception as e_metric:
            logger.warning(f"Metrics evaluation notice: {e_metric}")

        duration = round(time.time() - start_time, 3)
        logger.info(
            f"Market performance update complete in {duration}s. Analyzed {len(analyzed_stocks)} stocks and {len(analyzed_funds)} funds."
        )

        return {
            "status": "success",
            "stocks_analyzed": len(analyzed_stocks),
            "funds_analyzed": len(analyzed_funds),
            "duration_seconds": duration,
            "last_updated": _last_market_update_time.isoformat(),
        }

    except Exception as e:
        logger.error(f"Failed to execute daily market update: {e}", exc_info=True)
        return {
            "status": "failed",
            "error": str(e),
            "duration_seconds": round(time.time() - start_time, 3),
        }


def get_cached_analyzed_stocks() -> List[Dict[str, Any]]:
    return _cached_analyzed_stocks


def get_cached_analyzed_funds() -> List[Dict[str, Any]]:
    return _cached_analyzed_funds


def get_last_market_update_time() -> Optional[datetime]:
    return _last_market_update_time
