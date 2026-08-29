"""
scheduler.py

Background scheduler using APScheduler to periodically fetch market news,
deduplicate, analyze sentiment, update market context snapshots, and warm caches.
"""

import asyncio
import logging
from typing import Optional

logger = logging.getLogger("investwise.market_scheduler")


class MarketIntelligenceScheduler:
    """
    Periodic job scheduler for market data and news updates.
    """

    def __init__(self):
        self._scheduler = None
        self._is_running = False

    async def _job_refresh_news(self):
        try:
            from app.services.market_intelligence.news_service import news_service
            logger.info("Executing scheduled job: Refresh market news & classify")
            await news_service.fetch_and_process_news(limit=40, use_cache=False)
        except Exception as e:
            logger.warning(f"Error in news refresh job: {e}")

    async def _job_refresh_context_and_sentiment(self):
        try:
            from app.services.market_intelligence.market_context_engine import market_context_engine
            logger.info("Executing scheduled job: Update market context & sentiment snapshot")
            await market_context_engine.get_market_context(use_cache=False)
        except Exception as e:
            logger.warning(f"Error in market context refresh job: {e}")

    def start(self):
        """Starts the APScheduler background worker."""
        if self._is_running:
            return

        try:
            from apscheduler.schedulers.asyncio import AsyncIOScheduler

            self._scheduler = AsyncIOScheduler()
            # News update every 10 minutes
            self._scheduler.add_job(self._job_refresh_news, "interval", minutes=10, id="news_refresh")
            # Sentiment & context update every 15 minutes
            self._scheduler.add_job(self._job_refresh_context_and_sentiment, "interval", minutes=15, id="context_refresh")

            self._scheduler.start()
            self._is_running = True
            logger.info("MarketIntelligenceScheduler started successfully.")
        except Exception as e:
            logger.warning(f"Could not start APScheduler: {e}. Falling back to on-demand caching.")

    def shutdown(self):
        """Stops the scheduler gracefully."""
        if self._scheduler and self._is_running:
            try:
                self._scheduler.shutdown(wait=False)
                self._is_running = False
                logger.info("MarketIntelligenceScheduler shut down.")
            except Exception as e:
                logger.warning(f"Error during scheduler shutdown: {e}")


market_scheduler = MarketIntelligenceScheduler()
