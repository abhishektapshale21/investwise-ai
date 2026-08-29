"""
mf_data_provider.py

Provider interface and curated Indian mutual fund schemes dataset.
Covers premier direct-growth schemes across Large Cap, Mid Cap, Small Cap, Flexi Cap,
Index, ELSS, Hybrid, and Debt categories.
"""

from abc import ABC, abstractmethod
from datetime import date, timedelta
from typing import List, Dict, Any, Optional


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


def get_mutual_fund_provider() -> MutualFundDataProvider:
    return CuratedIndianMutualFundProvider()
