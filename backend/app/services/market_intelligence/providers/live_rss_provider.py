"""
live_rss_provider.py

Live RSS & Market Data provider for Indian & global financial news, live market indices
(Zerodha Kite Connect when configured / Yahoo Finance live fallback), and macro feeds.
"""

import asyncio
import html
import re
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import List, Dict, Any, Optional

import httpx

from app.core.config import settings
from app.services.market_intelligence.providers.base import MarketNewsProvider
from app.services.market_intelligence.providers.curated_provider import CuratedMarketNewsProvider


def _clean_html(raw: str) -> str:
    text = html.unescape(raw or "")
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _parse_pub_date(raw_date: Optional[str]) -> str:
    if not raw_date:
        return datetime.now(timezone.utc).isoformat()
    try:
        dt = parsedate_to_datetime(raw_date)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat()
    except Exception:
        return datetime.now(timezone.utc).isoformat()


class LiveRSSMarketNewsProvider(MarketNewsProvider):
    """
    Live news and market indices provider using financial RSS feeds,
    Zerodha Kite (when configured), and Yahoo Finance live market endpoints.
    """

    def __init__(self, rss_urls: Optional[List[tuple[str, str]]] = None):
        self.rss_sources = rss_urls or [
            ("Economic Times", "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms"),
            ("LiveMint", "https://www.livemint.com/rss/markets"),
            ("Google News Business", "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=en-IN&gl=IN&ceid=IN:en"),
        ]
        self.fallback = CuratedMarketNewsProvider()

    async def _fetch_rss_feed(self, client: httpx.AsyncClient, source_name: str, url: str) -> List[Dict[str, Any]]:
        items: List[Dict[str, Any]] = []
        try:
            resp = await client.get(url)
            if resp.status_code != 200:
                return items
            root = ET.fromstring(resp.text)
            for item in root.findall(".//item"):
                title = _clean_html(item.findtext("title") or "")
                desc = _clean_html(item.findtext("description") or "") or title
                link = (item.findtext("link") or "").strip()
                pub_date = _parse_pub_date(item.findtext("pubDate"))
                src_el = item.find("source")
                item_source = (src_el.text.strip() if src_el is not None and src_el.text else source_name)
                if title:
                    items.append({
                        "id": f"rss-{abs(hash(title)) % 10_000_000}",
                        "headline": title,
                        "summary": desc[:400],
                        "source": item_source,
                        "url": link,
                        "published_at": pub_date,
                        "category": "Market",
                        "sector": None,
                        "related_instruments": ["Nifty 50"],
                    })
        except Exception:
            pass
        return items

    async def fetch_query_news(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Fetches live topic/ticker-specific financial news from Google News India RSS."""
        encoded = urllib.parse.quote_plus(query)
        url = f"https://news.google.com/rss/search?q={encoded}&hl=en-IN&gl=IN&ceid=IN:en"
        async with httpx.AsyncClient(
            timeout=6.0, follow_redirects=True, headers={"User-Agent": "Mozilla/5.0"}
        ) as client:
            items = await self._fetch_rss_feed(client, "Google News India", url)
        return items[:limit]

    async def get_market_news(self, limit: int = 30) -> List[Dict[str, Any]]:
        async with httpx.AsyncClient(
            timeout=6.0, follow_redirects=True, headers={"User-Agent": "Mozilla/5.0"}
        ) as client:
            batches = await asyncio.gather(
                *(self._fetch_rss_feed(client, name, url) for name, url in self.rss_sources),
                return_exceptions=True,
            )

        articles: List[Dict[str, Any]] = []
        seen = set()
        for batch in batches:
            if isinstance(batch, list):
                for art in batch:
                    key = art["headline"].lower()
                    if key not in seen:
                        seen.add(key)
                        articles.append(art)

        articles.sort(key=lambda a: a.get("published_at", ""), reverse=True)
        if not articles:
            return await self.fallback.get_market_news(limit)
        return articles[:limit]

    async def get_sector_news(self, sector: str, limit: int = 15) -> List[Dict[str, Any]]:
        items = await self.fetch_query_news(f"{sector} sector stocks India NSE", limit=limit)
        if items:
            for it in items:
                it["sector"] = sector
                it["category"] = "Sector"
            return items
        return await self.fallback.get_sector_news(sector, limit)

    async def get_instrument_news(self, instrument: str, limit: int = 10) -> List[Dict[str, Any]]:
        items = await self.fetch_query_news(f"{instrument} India market", limit=limit)
        if items:
            return items
        return await self.fallback.get_instrument_news(instrument, limit)

    async def _fetch_yahoo_quote(self, client: httpx.AsyncClient, ticker: str) -> Optional[tuple[float, float]]:
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(ticker)}?interval=1d&range=5d"
            resp = await client.get(url)
            if resp.status_code != 200:
                return None
            result = ((resp.json().get("chart") or {}).get("result") or [None])[0]
            if not result:
                return None
            meta = result.get("meta") or {}
            closes = [c for c in (((result.get("indicators") or {}).get("quote") or [{}])[0].get("close") or []) if c is not None]
            curr = float(meta.get("regularMarketPrice") or (closes[-1] if closes else 0.0))
            prev = float(closes[-2] if len(closes) >= 2 else (meta.get("chartPreviousClose") or curr))
            if curr > 0:
                return curr, prev
        except Exception:
            pass
        return None

    async def _fetch_rbi_rates(self, client: httpx.AsyncClient) -> Dict[str, float]:
        rates: Dict[str, float] = {}
        try:
            resp = await client.get("https://www.rbi.org.in/")
            if resp.status_code == 200:
                clean = _clean_html(resp.text)
                m_repo = re.search(r"Policy Repo Rate\s*:\s*([0-9.]+)\s*%", clean)
                if m_repo:
                    rates["repo_rate"] = round(float(m_repo.group(1)), 2)

                gs_matches = re.findall(r"GS\s+(20\d{2})\s*:\s*([0-9.]+)\s*%", clean)
                if gs_matches:
                    target_year = datetime.now(timezone.utc).year + 10
                    best_yr, best_yield = min(
                        ((int(yr), float(yld)) for yr, yld in gs_matches),
                        key=lambda item: abs(item[0] - target_year),
                    )
                    rates["india_10y_yield"] = round(best_yield, 2)
                    rates["india_10y_year"] = float(best_yr)
        except Exception:
            pass
        return rates

    async def _fetch_worldbank_latest(self, client: httpx.AsyncClient, indicator: str) -> Optional[tuple[str, float]]:
        try:
            resp = await client.get(
                f"https://api.worldbank.org/v2/country/IND/indicator/{indicator}?format=json&per_page=5"
            )
            if resp.status_code == 200:
                data = resp.json()
                if isinstance(data, list) and len(data) > 1 and isinstance(data[1], list):
                    for row in data[1]:
                        if row.get("value") is not None:
                            return str(row.get("date")), round(float(row["value"]), 2)
        except Exception:
            pass
        return None

    async def get_economic_indicators(self) -> Dict[str, Any]:
        indicators = await self.fallback.get_economic_indicators()
        async with httpx.AsyncClient(
            timeout=7.0, follow_redirects=True, headers={"User-Agent": "Mozilla/5.0"}
        ) as client:
            brent, us_rate, rbi_rates, wb_cpi, wb_gdp = await asyncio.gather(
                self._fetch_yahoo_quote(client, "BZ=F"),
                self._fetch_yahoo_quote(client, "^IRX"),
                self._fetch_rbi_rates(client),
                self._fetch_worldbank_latest(client, "FP.CPI.TOTL.ZG"),
                self._fetch_worldbank_latest(client, "NY.GDP.MKTP.KD.ZG"),
                return_exceptions=True,
            )

        if isinstance(rbi_rates, dict):
            if "repo_rate" in rbi_rates:
                indicators["rbi_repo_rate"] = {
                    "value": rbi_rates["repo_rate"],
                    "unit": "%",
                    "period": "RBI Live",
                    "status": "Neutral",
                    "stance": "Live RBI Policy Rate",
                }
            if "india_10y_yield" in rbi_rates:
                indicators["india_10y_yield"] = {
                    "value": rbi_rates["india_10y_yield"],
                    "unit": "%",
                    "period": f"GS {int(rbi_rates.get('india_10y_year', 2036))} (RBI Live)",
                    "status": "Live G-Sec",
                    "trend": "Live",
                }
        if isinstance(wb_cpi, tuple):
            yr, cpi_val = wb_cpi
            indicators["cpi_inflation"] = {
                "value": cpi_val,
                "unit": "%",
                "period": f"World Bank {yr}",
                "status": "Low / Benign" if cpi_val < 4.0 else ("Moderate" if cpi_val <= 6.0 else "Elevated"),
                "target": "4.0%",
            }
        if isinstance(wb_gdp, tuple):
            yr, gdp_val = wb_gdp
            indicators["gdp_growth"] = {
                "value": gdp_val,
                "unit": "%",
                "period": f"World Bank {yr}",
                "status": "Strong" if gdp_val >= 6.5 else "Moderate",
                "target": "> 7.0%",
            }
        if isinstance(us_rate, tuple):
            indicators["us_fed_funds_rate"] = {
                "value": round(us_rate[0], 2),
                "unit": "%",
                "period": "US 13W T-Bill (Live)",
                "status": "Live Market Rate",
                "bias": "Market-implied",
            }
        if isinstance(brent, tuple):
            indicators["crude_oil_brent"] = {
                "value": round(brent[0], 2),
                "unit": "USD/bbl",
                "period": "Live Spot",
                "status": "Elevated" if brent[0] > 85 else "Rangebound",
            }
        return indicators

    async def get_market_indices(self) -> List[Dict[str, Any]]:
        fallback_indices = await self.fallback.get_market_indices()
        fallback_map = {item["symbol"]: item for item in fallback_indices}

        # Try Zerodha Kite Connect first for Indian equity indices if configured
        kite_quotes: Dict[str, Dict[str, Any]] = {}
        if settings.ZERODHA_API_KEY and settings.ZERODHA_ACCESS_TOKEN:
            kite_map = {
                "^NSEI": "NSE:NIFTY 50",
                "^BSESN": "BSE:SENSEX",
                "^NSEBANK": "NSE:NIFTY BANK",
                "^CNXIT": "NSE:NIFTY IT",
            }
            try:
                async with httpx.AsyncClient(timeout=6.0) as client:
                    resp = await client.get(
                        "https://api.kite.trade/quote",
                        params=[("i", v) for v in kite_map.values()],
                        headers={
                            "X-Kite-Version": "3",
                            "Authorization": f"token {settings.ZERODHA_API_KEY}:{settings.ZERODHA_ACCESS_TOKEN}",
                        },
                    )
                    if resp.status_code == 200 and resp.json().get("status") == "success":
                        raw_data = resp.json().get("data") or {}
                        for sym, k_key in kite_map.items():
                            if k_key in raw_data:
                                kite_quotes[sym] = raw_data[k_key]
            except Exception:
                pass

        yahoo_tickers = ["^NSEI", "^BSESN", "^NSEBANK", "^CNXIT", "GC=F", "INR=X"]
        async with httpx.AsyncClient(timeout=6.0, follow_redirects=True, headers={"User-Agent": "Mozilla/5.0"}) as client:
            yahoo_res, rbi_rates = await asyncio.gather(
                asyncio.gather(*(self._fetch_yahoo_quote(client, t) for t in yahoo_tickers), return_exceptions=True),
                self._fetch_rbi_rates(client),
            )
        yahoo_map = {
            t: res for t, res in zip(yahoo_tickers, yahoo_res) if isinstance(res, tuple)
        }

        def build_item(name: str, sym: str, curr: float, prev: float) -> Dict[str, Any]:
            chg = round(curr - prev, 2)
            chg_pct = round((chg / prev) * 100.0, 2) if prev else 0.0
            trend = "up" if chg_pct > 0.05 else ("down" if chg_pct < -0.05 else "flat")
            return {
                "name": name,
                "symbol": sym,
                "value": round(curr, 2),
                "change": chg,
                "change_pct": chg_pct,
                "trend": trend,
            }

        indices: List[Dict[str, Any]] = []
        equity_specs = [
            ("Nifty 50", "^NSEI"),
            ("BSE Sensex", "^BSESN"),
            ("Bank Nifty", "^NSEBANK"),
            ("Nifty IT", "^CNXIT"),
        ]
        for name, sym in equity_specs:
            if sym in kite_quotes and kite_quotes[sym].get("last_price"):
                kq = kite_quotes[sym]
                curr = float(kq["last_price"])
                prev = float((kq.get("ohlc") or {}).get("close") or curr)
                indices.append(build_item(name, sym, curr, prev))
            elif sym in yahoo_map:
                curr, prev = yahoo_map[sym]
                indices.append(build_item(name, sym, curr, prev))
            elif sym in fallback_map:
                indices.append(fallback_map[sym])

        # Gold (10g INR) from GC=F * INR=X
        if "GC=F" in yahoo_map and "INR=X" in yahoo_map:
            gold_curr_usd, gold_prev_usd = yahoo_map["GC=F"]
            fx_curr, fx_prev = yahoo_map["INR=X"]
            gold_inr_curr = (gold_curr_usd * fx_curr * 10.0) / 31.1035
            gold_inr_prev = (gold_prev_usd * fx_prev * 10.0) / 31.1035
            indices.append(build_item("Gold (10g INR)", "GOLD", gold_inr_curr, gold_inr_prev))
        elif "GOLD" in fallback_map:
            indices.append(fallback_map["GOLD"])

        # USD / INR
        if "INR=X" in yahoo_map:
            curr, prev = yahoo_map["INR=X"]
            indices.append(build_item("USD / INR", "USDINR", curr, prev))
        elif "USDINR" in fallback_map:
            indices.append(fallback_map["USDINR"])

        if isinstance(rbi_rates, dict) and "india_10y_yield" in rbi_rates:
            live_10y = rbi_rates["india_10y_yield"]
            prev_10y = fallback_map.get("IN10Y", {}).get("value", live_10y)
            indices.append(build_item("India 10Y G-Sec", "IN10Y", live_10y, prev_10y))
        elif "IN10Y" in fallback_map:
            indices.append(fallback_map["IN10Y"])

        return indices
