"""
mf_data_provider.py

Provider interface and curated Indian mutual fund schemes dataset.
Covers premier direct-growth schemes across Large Cap, Mid Cap, Small Cap, Flexi Cap,
Index, ELSS, Hybrid, and Debt categories.
"""

from abc import ABC, abstractmethod
from datetime import date, datetime, timedelta
from typing import List, Dict, Any, Optional
import asyncio
import logging
import time
import httpx

from app.core.config import settings

logger = logging.getLogger("investwise.mf_data_provider")


class MutualFundDataProvider(ABC):
    """
    Abstract interface for Mutual Fund data providers.
    """

    @abstractmethod
    async def get_all_funds(self) -> List[Dict[str, Any]]:
        """Fetch all mutual fund master records."""
        pass

    @abstractmethod
    async def get_fund(self, scheme_code: str) -> Optional[Dict[str, Any]]:
        """Fetch a specific mutual fund by scheme code."""
        pass

    @abstractmethod
    async def get_nav_history(self, scheme_code: str, days: int = 365) -> List[Dict[str, Any]]:
        """Fetch daily historical NAV series."""
        pass


class CuratedIndianMutualFundProvider(MutualFundDataProvider):
    """
    Curated Indian mutual funds data provider with realistic historical NAVs and metadata.
    """

    def __init__(self):
        self._funds_master = self._init_funds_master()

    def _init_funds_master(self) -> List[Dict[str, Any]]:
        return [
            # Large Cap Funds
            {
                "scheme_code": "120503",
                "scheme_name": "ICICI Prudential Bluechip Fund - Direct Plan - Growth",
                "fund_house": "ICICI Prudential Mutual Fund",
                "category": "Large Cap",
                "sub_category": "Large Cap Fund",
                "plan_type": "Direct",
                "option_type": "Growth",
                "current_nav": 118.45,
                "nav_date": date.today().isoformat(),
                "aum_cr": 58400.0,
                "expense_ratio": 0.88,
                "benchmark": "NIFTY 100 TRI",
                "fund_age_years": 11.5,
                "risk_level": "Very High",
                "expected_cagr_3y": 18.5,
                "expected_cagr_5y": 17.2,
                "volatility": 12.8,
                "max_drawdown": 14.5,
                "sharpe_ratio": 1.25,
                "alpha": 2.4,
                "beta": 0.92,
            },
            {
                "scheme_code": "118989",
                "scheme_name": "HDFC Top 100 Fund - Direct Plan - Growth",
                "fund_house": "HDFC Mutual Fund",
                "category": "Large Cap",
                "sub_category": "Large Cap Fund",
                "plan_type": "Direct",
                "option_type": "Growth",
                "current_nav": 1054.20,
                "nav_date": date.today().isoformat(),
                "aum_cr": 36200.0,
                "expense_ratio": 1.05,
                "benchmark": "NIFTY 100 TRI",
                "fund_age_years": 11.5,
                "risk_level": "Very High",
                "expected_cagr_3y": 19.8,
                "expected_cagr_5y": 16.5,
                "volatility": 13.5,
                "max_drawdown": 15.2,
                "sharpe_ratio": 1.22,
                "alpha": 2.1,
                "beta": 0.96,
            },
            {
                "scheme_code": "119598",
                "scheme_name": "SBI Bluechip Fund - Direct Plan - Growth",
                "fund_house": "SBI Mutual Fund",
                "category": "Large Cap",
                "sub_category": "Large Cap Fund",
                "plan_type": "Direct",
                "option_type": "Growth",
                "current_nav": 92.30,
                "nav_date": date.today().isoformat(),
                "aum_cr": 48500.0,
                "expense_ratio": 0.82,
                "benchmark": "S&P BSE 100 TRI",
                "fund_age_years": 11.5,
                "risk_level": "Very High",
                "expected_cagr_3y": 17.2,
                "expected_cagr_5y": 15.8,
                "volatility": 12.4,
                "max_drawdown": 13.8,
                "sharpe_ratio": 1.15,
                "alpha": 1.6,
                "beta": 0.89,
            },

            # Flexi Cap Funds
            {
                "scheme_code": "122639",
                "scheme_name": "Parag Parikh Flexi Cap Fund - Direct Plan - Growth",
                "fund_house": "PPFAS Mutual Fund",
                "category": "Flexi Cap",
                "sub_category": "Flexi Cap Fund",
                "plan_type": "Direct",
                "option_type": "Growth",
                "current_nav": 82.60,
                "nav_date": date.today().isoformat(),
                "aum_cr": 72500.0,
                "expense_ratio": 0.62,
                "benchmark": "NIFTY 500 TRI",
                "fund_age_years": 11.2,
                "risk_level": "Very High",
                "expected_cagr_3y": 21.5,
                "expected_cagr_5y": 22.8,
                "volatility": 11.2,
                "max_drawdown": 12.5,
                "sharpe_ratio": 1.65,
                "alpha": 4.8,
                "beta": 0.74,
            },
            {
                "scheme_code": "118968",
                "scheme_name": "HDFC Flexi Cap Fund - Direct Plan - Growth",
                "fund_house": "HDFC Mutual Fund",
                "category": "Flexi Cap",
                "sub_category": "Flexi Cap Fund",
                "plan_type": "Direct",
                "option_type": "Growth",
                "current_nav": 1940.50,
                "nav_date": date.today().isoformat(),
                "aum_cr": 61200.0,
                "expense_ratio": 0.80,
                "benchmark": "NIFTY 500 TRI",
                "fund_age_years": 11.5,
                "risk_level": "Very High",
                "expected_cagr_3y": 24.2,
                "expected_cagr_5y": 21.4,
                "volatility": 13.8,
                "max_drawdown": 16.0,
                "sharpe_ratio": 1.45,
                "alpha": 3.8,
                "beta": 0.98,
            },

            # Mid Cap Funds
            {
                "scheme_code": "127042",
                "scheme_name": "Motilal Oswal Midcap Fund - Direct Plan - Growth",
                "fund_house": "Motilal Oswal Mutual Fund",
                "category": "Mid Cap",
                "sub_category": "Mid Cap Fund",
                "plan_type": "Direct",
                "option_type": "Growth",
                "current_nav": 112.40,
                "nav_date": date.today().isoformat(),
                "aum_cr": 18900.0,
                "expense_ratio": 0.68,
                "benchmark": "NIFTY Midcap 150 TRI",
                "fund_age_years": 10.4,
                "risk_level": "Very High",
                "expected_cagr_3y": 32.5,
                "expected_cagr_5y": 28.2,
                "volatility": 15.2,
                "max_drawdown": 17.5,
                "sharpe_ratio": 1.85,
                "alpha": 6.2,
                "beta": 0.88,
            },
            {
                "scheme_code": "118955",
                "scheme_name": "HDFC Mid-Cap Opportunities Fund - Direct Plan - Growth",
                "fund_house": "HDFC Mutual Fund",
                "category": "Mid Cap",
                "sub_category": "Mid Cap Fund",
                "plan_type": "Direct",
                "option_type": "Growth",
                "current_nav": 182.10,
                "nav_date": date.today().isoformat(),
                "aum_cr": 71000.0,
                "expense_ratio": 0.74,
                "benchmark": "NIFTY Midcap 150 TRI",
                "fund_age_years": 11.5,
                "risk_level": "Very High",
                "expected_cagr_3y": 28.4,
                "expected_cagr_5y": 25.6,
                "volatility": 14.8,
                "max_drawdown": 16.8,
                "sharpe_ratio": 1.62,
                "alpha": 4.5,
                "beta": 0.92,
            },
            {
                "scheme_code": "120586",
                "scheme_name": "Nippon India Growth Fund - Direct Plan - Growth",
                "fund_house": "Nippon India Mutual Fund",
                "category": "Mid Cap",
                "sub_category": "Mid Cap Fund",
                "plan_type": "Direct",
                "option_type": "Growth",
                "current_nav": 3840.20,
                "nav_date": date.today().isoformat(),
                "aum_cr": 32400.0,
                "expense_ratio": 0.85,
                "benchmark": "NIFTY Midcap 150 TRI",
                "fund_age_years": 11.5,
                "risk_level": "Very High",
                "expected_cagr_3y": 29.8,
                "expected_cagr_5y": 26.1,
                "volatility": 15.6,
                "max_drawdown": 18.2,
                "sharpe_ratio": 1.58,
                "alpha": 4.8,
                "beta": 0.95,
            },

            # Small Cap Funds
            {
                "scheme_code": "120828",
                "scheme_name": "Quant Small Cap Fund - Direct Plan - Growth",
                "fund_house": "Quant Mutual Fund",
                "category": "Small Cap",
                "sub_category": "Small Cap Fund",
                "plan_type": "Direct",
                "option_type": "Growth",
                "current_nav": 264.80,
                "nav_date": date.today().isoformat(),
                "aum_cr": 24200.0,
                "expense_ratio": 0.64,
                "benchmark": "NIFTY Smallcap 250 TRI",
                "fund_age_years": 11.2,
                "risk_level": "Very High",
                "expected_cagr_3y": 36.2,
                "expected_cagr_5y": 38.5,
                "volatility": 18.4,
                "max_drawdown": 22.0,
                "sharpe_ratio": 1.95,
                "alpha": 8.5,
                "beta": 1.05,
            },
            {
                "scheme_code": "120594",
                "scheme_name": "Nippon India Small Cap Fund - Direct Plan - Growth",
                "fund_house": "Nippon India Mutual Fund",
                "category": "Small Cap",
                "sub_category": "Small Cap Fund",
                "plan_type": "Direct",
                "option_type": "Growth",
                "current_nav": 178.50,
                "nav_date": date.today().isoformat(),
                "aum_cr": 60500.0,
                "expense_ratio": 0.68,
                "benchmark": "NIFTY Smallcap 250 TRI",
                "fund_age_years": 11.5,
                "risk_level": "Very High",
                "expected_cagr_3y": 32.8,
                "expected_cagr_5y": 31.4,
                "volatility": 16.5,
                "max_drawdown": 19.5,
                "sharpe_ratio": 1.78,
                "alpha": 6.8,
                "beta": 0.94,
            },

            # Index Funds
            {
                "scheme_code": "120716",
                "scheme_name": "UTI Nifty 50 Index Fund - Direct Plan - Growth",
                "fund_house": "UTI Mutual Fund",
                "category": "Index Fund",
                "sub_category": "Index Fund",
                "plan_type": "Direct",
                "option_type": "Growth",
                "current_nav": 184.20,
                "nav_date": date.today().isoformat(),
                "aum_cr": 19200.0,
                "expense_ratio": 0.18,
                "benchmark": "NIFTY 50 TRI",
                "fund_age_years": 11.5,
                "risk_level": "Very High",
                "expected_cagr_3y": 16.2,
                "expected_cagr_5y": 16.8,
                "volatility": 13.0,
                "max_drawdown": 14.8,
                "sharpe_ratio": 1.18,
                "alpha": 0.05,
                "beta": 1.0,
            },
            {
                "scheme_code": "148810",
                "scheme_name": "Navi Nifty 50 Index Fund - Direct Plan - Growth",
                "fund_house": "Navi Mutual Fund",
                "category": "Index Fund",
                "sub_category": "Index Fund",
                "plan_type": "Direct",
                "option_type": "Growth",
                "current_nav": 16.85,
                "nav_date": date.today().isoformat(),
                "aum_cr": 2100.0,
                "expense_ratio": 0.06,
                "benchmark": "NIFTY 50 TRI",
                "fund_age_years": 3.2,
                "risk_level": "Very High",
                "expected_cagr_3y": 16.3,
                "expected_cagr_5y": 16.8,
                "volatility": 13.0,
                "max_drawdown": 14.8,
                "sharpe_ratio": 1.20,
                "alpha": 0.08,
                "beta": 1.0,
            },

            # ELSS Tax Saver Funds
            {
                "scheme_code": "135781",
                "scheme_name": "Mirae Asset ELSS Tax Saver Fund - Direct Plan - Growth",
                "fund_house": "Mirae Asset Mutual Fund",
                "category": "ELSS",
                "sub_category": "ELSS / Tax Planning",
                "plan_type": "Direct",
                "option_type": "Growth",
                "current_nav": 48.90,
                "nav_date": date.today().isoformat(),
                "aum_cr": 23800.0,
                "expense_ratio": 0.65,
                "benchmark": "NIFTY 500 TRI",
                "fund_age_years": 8.8,
                "risk_level": "Very High",
                "expected_cagr_3y": 19.5,
                "expected_cagr_5y": 19.8,
                "volatility": 13.5,
                "max_drawdown": 15.4,
                "sharpe_ratio": 1.35,
                "alpha": 2.8,
                "beta": 0.94,
            },
            {
                "scheme_code": "120847",
                "scheme_name": "Quant ELSS Tax Saver Fund - Direct Plan - Growth",
                "fund_house": "Quant Mutual Fund",
                "category": "ELSS",
                "sub_category": "ELSS / Tax Planning",
                "plan_type": "Direct",
                "option_type": "Growth",
                "current_nav": 412.50,
                "nav_date": date.today().isoformat(),
                "aum_cr": 11500.0,
                "expense_ratio": 0.72,
                "benchmark": "NIFTY 500 TRI",
                "fund_age_years": 11.2,
                "risk_level": "Very High",
                "expected_cagr_3y": 28.5,
                "expected_cagr_5y": 32.0,
                "volatility": 16.2,
                "max_drawdown": 18.5,
                "sharpe_ratio": 1.72,
                "alpha": 6.4,
                "beta": 1.02,
            },

            # Hybrid / Balanced Advantage Funds
            {
                "scheme_code": "120365",
                "scheme_name": "ICICI Prudential Equity & Debt Fund - Direct Plan - Growth",
                "fund_house": "ICICI Prudential Mutual Fund",
                "category": "Hybrid",
                "sub_category": "Aggressive Hybrid Fund",
                "plan_type": "Direct",
                "option_type": "Growth",
                "current_nav": 365.20,
                "nav_date": date.today().isoformat(),
                "aum_cr": 42000.0,
                "expense_ratio": 0.92,
                "benchmark": "CRISIL Hybrid 35+65 Aggressive Index",
                "fund_age_years": 11.5,
                "risk_level": "High",
                "expected_cagr_3y": 23.4,
                "expected_cagr_5y": 20.8,
                "volatility": 10.5,
                "max_drawdown": 11.2,
                "sharpe_ratio": 1.75,
                "alpha": 5.2,
                "beta": 0.78,
            },

            # Debt Funds
            {
                "scheme_code": "119062",
                "scheme_name": "HDFC Corporate Bond Fund - Direct Plan - Growth",
                "fund_house": "HDFC Mutual Fund",
                "category": "Debt",
                "sub_category": "Corporate Bond Fund",
                "plan_type": "Direct",
                "option_type": "Growth",
                "current_nav": 31.45,
                "nav_date": date.today().isoformat(),
                "aum_cr": 28400.0,
                "expense_ratio": 0.32,
                "benchmark": "CRISIL Corporate Bond Index",
                "fund_age_years": 11.5,
                "risk_level": "Moderate",
                "expected_cagr_3y": 7.6,
                "expected_cagr_5y": 7.4,
                "volatility": 2.2,
                "max_drawdown": 1.8,
                "sharpe_ratio": 1.60,
                "alpha": 0.8,
                "beta": 0.35,
            },
        ]

    async def get_all_funds(self) -> List[Dict[str, Any]]:
        return self._funds_master

    async def get_fund(self, scheme_code: str) -> Optional[Dict[str, Any]]:
        code = str(scheme_code).strip()
        for f in self._funds_master:
            if f["scheme_code"] == code:
                return f
        return None

    async def get_nav_history(self, scheme_code: str, days: int = 365) -> List[Dict[str, Any]]:
        fund = await self.get_fund(scheme_code)
        if not fund:
            return []

        curr_nav = fund["current_nav"]
        cagr_1y = fund.get("expected_cagr_3y", 15.0)
        daily_drift = (cagr_1y / 100.0) / 252.0
        vol = (fund.get("volatility", 12.0) / 100.0) / 15.87

        now = date.today()
        nav_points = []
        nav = curr_nav

        for i in range(days):
            day_d = now - timedelta(days=i)
            if day_d.weekday() >= 5:
                continue

            seed_val = (day_d.toordinal() * 41 + hash(scheme_code)) % 1000 / 1000.0
            noise = (seed_val - 0.49) * vol

            nav_points.append({
                "date": day_d.isoformat(),
                "nav": round(nav, 4),
            })

            nav = nav / (1.0 + daily_drift + noise)

        nav_points.reverse()
        return nav_points


class MFAPIMutualFundProvider(MutualFundDataProvider):
    """
    Live Indian Mutual Fund provider backed by MFAPI.in (official AMFI daily NAVs),
    Kuvera live scheme metadata (AUM, expense ratio, start date), and live Nifty 50
    benchmark series for real alpha/beta computation.
    """

    BASE_URL = "https://api.mfapi.in/mf"
    KUVERA_URL = "https://mf.captnemo.in/kuvera"

    def __init__(self, cache_ttl_seconds: int = 600):
        self._fallback = CuratedIndianMutualFundProvider()
        self._cache_ttl = cache_ttl_seconds
        self._scheme_cache: Dict[str, tuple[float, Dict[str, Any]]] = {}
        self._kuvera_cache: Dict[str, tuple[float, Dict[str, Any]]] = {}
        self._nifty_cache: Optional[tuple[float, Dict[str, float]]] = None

    async def _fetch_scheme(self, client: httpx.AsyncClient, scheme_code: str) -> Optional[Dict[str, Any]]:
        code = str(scheme_code).strip()
        cached = self._scheme_cache.get(code)
        if cached and (time.time() - cached[0]) < self._cache_ttl:
            return cached[1]

        try:
            resp = await client.get(f"{self.BASE_URL}/{code}")
            if resp.status_code == 200:
                payload = resp.json()
                if payload.get("status") == "SUCCESS" and payload.get("data"):
                    self._scheme_cache[code] = (time.time(), payload)
                    return payload
        except Exception as exc:
            logger.debug(f"MFAPI fetch error for {code}: {exc}")
        return None

    async def _fetch_kuvera(self, client: httpx.AsyncClient, isin: Optional[str]) -> Optional[Dict[str, Any]]:
        if not isin:
            return None
        cached = self._kuvera_cache.get(isin)
        if cached and (time.time() - cached[0]) < self._cache_ttl:
            return cached[1]
        try:
            resp = await client.get(f"{self.KUVERA_URL}/{isin}")
            if resp.status_code == 200:
                arr = resp.json()
                if isinstance(arr, list) and arr:
                    self._kuvera_cache[isin] = (time.time(), arr[0])
                    return arr[0]
        except Exception as exc:
            logger.debug(f"Kuvera metadata error for {isin}: {exc}")
        return None

    async def _fetch_nifty_closes(self, client: httpx.AsyncClient) -> Dict[str, float]:
        if self._nifty_cache and (time.time() - self._nifty_cache[0]) < self._cache_ttl:
            return self._nifty_cache[1]
        try:
            resp = await client.get(
                "https://query1.finance.yahoo.com/v8/finance/chart/%5ENSEI?interval=1d&range=2y",
                headers={"User-Agent": "Mozilla/5.0"},
            )
            if resp.status_code == 200:
                res = ((resp.json().get("chart") or {}).get("result") or [None])[0]
                if res:
                    ts_list = res.get("timestamp") or []
                    closes = (((res.get("indicators") or {}).get("quote") or [{}])[0].get("close") or [])
                    nifty_map: Dict[str, float] = {}
                    for ts, c in zip(ts_list, closes):
                        if c is not None and c > 0:
                            dt_str = datetime.fromtimestamp(ts).date().isoformat()
                            nifty_map[dt_str] = float(c)
                    if nifty_map:
                        self._nifty_cache = (time.time(), nifty_map)
                        return nifty_map
        except Exception as exc:
            logger.debug(f"Nifty benchmark fetch error: {exc}")
        return {}

    def _compute_alpha_beta(
        self, history: List[Dict[str, Any]], nifty_map: Dict[str, float]
    ) -> Optional[tuple[float, float]]:
        if len(history) < 60 or len(nifty_map) < 60:
            return None
        # Align last ~252 NAV points with Nifty closes on matching dates
        aligned = [(h["date"], h["nav"], nifty_map[h["date"]]) for h in history[-260:] if h["date"] in nifty_map]
        if len(aligned) < 40:
            return None

        f_rets: List[float] = []
        m_rets: List[float] = []
        for i in range(1, len(aligned)):
            f_prev, f_curr = aligned[i - 1][1], aligned[i][1]
            m_prev, m_curr = aligned[i - 1][2], aligned[i][2]
            if f_prev > 0 and m_prev > 0:
                f_rets.append((f_curr - f_prev) / f_prev)
                m_rets.append((m_curr - m_prev) / m_prev)

        if len(f_rets) < 30:
            return None
        mean_f = sum(f_rets) / len(f_rets)
        mean_m = sum(m_rets) / len(m_rets)
        cov = sum((fr - mean_f) * (mr - mean_m) for fr, mr in zip(f_rets, m_rets))
        var_m = sum((mr - mean_m) ** 2 for mr in m_rets)
        if var_m <= 0:
            return None

        beta = round(cov / var_m, 2)
        fund_1y = ((aligned[-1][1] - aligned[0][1]) / aligned[0][1]) * 100.0
        mkt_1y = ((aligned[-1][2] - aligned[0][2]) / aligned[0][2]) * 100.0
        rf = 6.5
        alpha = round(fund_1y - (rf + beta * (mkt_1y - rf)), 2)
        return alpha, beta

    def _parse_nav_history(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        # MFAPI returns newest-first with date as dd-mm-yyyy
        points: List[Dict[str, Any]] = []
        for entry in raw_data:
            raw_date = entry.get("date")
            raw_nav = entry.get("nav")
            if not raw_date or not raw_nav:
                continue
            try:
                dt_iso = datetime.strptime(raw_date, "%d-%m-%Y").date().isoformat()
                nav_val = float(raw_nav)
                if nav_val > 0:
                    points.append({"date": dt_iso, "nav": round(nav_val, 4)})
            except Exception:
                continue
        points.sort(key=lambda x: x["date"])
        return points

    def _calc_cagr(self, start_nav: float, end_nav: float, years: float) -> Optional[float]:
        if start_nav > 0 and end_nav > 0 and years > 0:
            return round(((end_nav / start_nav) ** (1.0 / years) - 1.0) * 100.0, 2)
        return None

    def _merge_fund(
        self,
        base: Dict[str, Any],
        payload: Dict[str, Any],
        kuvera: Optional[Dict[str, Any]] = None,
        nifty_map: Optional[Dict[str, float]] = None,
    ) -> Dict[str, Any]:
        meta = payload.get("meta") or {}
        history = self._parse_nav_history(payload.get("data") or [])
        merged = dict(base)
        if meta.get("scheme_name"):
            merged["scheme_name"] = meta["scheme_name"]
        if meta.get("fund_house"):
            merged["fund_house"] = meta["fund_house"]
        if history:
            latest = history[-1]
            merged["current_nav"] = latest["nav"]
            merged["nav_date"] = latest["date"]
            if len(history) >= 750:
                cagr_3y = self._calc_cagr(history[-750]["nav"], latest["nav"], 3.0)
                if cagr_3y is not None:
                    merged["expected_cagr_3y"] = cagr_3y
            if len(history) >= 1250:
                cagr_5y = self._calc_cagr(history[-1250]["nav"], latest["nav"], 5.0)
                if cagr_5y is not None:
                    merged["expected_cagr_5y"] = cagr_5y

        if kuvera:
            if kuvera.get("aum"):
                try:
                    # Kuvera AUM is reported in Rs 10 Lakh (0.1 Cr) units
                    merged["aum_cr"] = round(float(kuvera["aum"]) / 10.0, 1)
                except Exception:
                    pass
            if kuvera.get("expense_ratio"):
                try:
                    merged["expense_ratio"] = round(float(kuvera["expense_ratio"]), 2)
                except Exception:
                    pass
            if kuvera.get("start_date"):
                try:
                    sd = datetime.strptime(kuvera["start_date"], "%Y-%m-%d").date()
                    merged["fund_age_years"] = round((date.today() - sd).days / 365.25, 1)
                except Exception:
                    pass
            if kuvera.get("crisil_rating"):
                cr = str(kuvera["crisil_rating"]).replace(" Risk", "").strip()
                if cr:
                    merged["risk_level"] = cr

        if nifty_map and history:
            ab = self._compute_alpha_beta(history, nifty_map)
            if ab is not None:
                merged["alpha"], merged["beta"] = ab

        merged["data_source"] = "mfapi_live"
        return merged

    async def get_all_funds(self) -> List[Dict[str, Any]]:
        base_funds = await self._fallback.get_all_funds()
        async with httpx.AsyncClient(timeout=10.0) as client:
            responses, nifty_map = await asyncio.gather(
                asyncio.gather(*(self._fetch_scheme(client, f["scheme_code"]) for f in base_funds), return_exceptions=True),
                self._fetch_nifty_closes(client),
            )
            isins = [
                ((p.get("meta") or {}).get("isin_growth") or (p.get("meta") or {}).get("isin_div_reinvestment"))
                if isinstance(p, dict)
                else None
                for p in responses
            ]
            kuveras = await asyncio.gather(
                *(self._fetch_kuvera(client, isin) for isin in isins),
                return_exceptions=True,
            )

        results: List[Dict[str, Any]] = []
        for base, payload, kuv in zip(base_funds, responses, kuveras):
            if isinstance(payload, dict):
                results.append(
                    self._merge_fund(
                        base,
                        payload,
                        kuvera=kuv if isinstance(kuv, dict) else None,
                        nifty_map=nifty_map if isinstance(nifty_map, dict) else None,
                    )
                )
            else:
                item = dict(base)
                item["data_source"] = "curated"
                results.append(item)
        return results

    async def get_fund(self, scheme_code: str) -> Optional[Dict[str, Any]]:
        code = str(scheme_code).strip()
        base = await self._fallback.get_fund(code)
        async with httpx.AsyncClient(timeout=10.0) as client:
            payload, nifty_map = await asyncio.gather(
                self._fetch_scheme(client, code),
                self._fetch_nifty_closes(client),
            )
            kuv = None
            if payload:
                meta = payload.get("meta") or {}
                isin = meta.get("isin_growth") or meta.get("isin_div_reinvestment")
                kuv = await self._fetch_kuvera(client, isin)

        if payload and base:
            return self._merge_fund(base, payload, kuvera=kuv, nifty_map=nifty_map)
        if payload and not base:
            meta = payload.get("meta") or {}
            history = self._parse_nav_history(payload.get("data") or [])
            latest = history[-1] if history else {"nav": 0.0, "date": date.today().isoformat()}
            item = {
                "scheme_code": code,
                "scheme_name": meta.get("scheme_name", f"Scheme {code}"),
                "fund_house": meta.get("fund_house", "Mutual Fund"),
                "category": meta.get("scheme_category", "Equity"),
                "sub_category": meta.get("scheme_type", "Open Ended"),
                "plan_type": "Direct",
                "option_type": "Growth",
                "current_nav": latest["nav"],
                "nav_date": latest["date"],
                "aum_cr": 0.0,
                "expense_ratio": 0.8,
                "benchmark": "NIFTY 500 TRI",
                "fund_age_years": 5.0,
                "risk_level": "Very High",
                "expected_cagr_3y": 15.0,
                "expected_cagr_5y": 14.0,
                "volatility": 12.0,
                "max_drawdown": 15.0,
                "sharpe_ratio": 1.1,
                "alpha": 1.5,
                "beta": 0.95,
                "data_source": "mfapi_live",
            }
            return self._merge_fund(item, payload, kuvera=kuv, nifty_map=nifty_map)
        return base

    async def get_nav_history(self, scheme_code: str, days: int = 365) -> List[Dict[str, Any]]:
        code = str(scheme_code).strip()
        async with httpx.AsyncClient(timeout=10.0) as client:
            payload = await self._fetch_scheme(client, code)
        if payload:
            history = self._parse_nav_history(payload.get("data") or [])
            if history:
                cutoff = (date.today() - timedelta(days=days)).isoformat()
                filtered = [pt for pt in history if pt["date"] >= cutoff]
                return filtered if len(filtered) >= 5 else history[-days:]
        return await self._fallback.get_nav_history(code, days=days)


def get_mutual_fund_provider() -> MutualFundDataProvider:
    provider_name = (settings.MF_DATA_PROVIDER or "mfapi").lower()
    if provider_name == "mfapi":
        return MFAPIMutualFundProvider()
    return CuratedIndianMutualFundProvider()
