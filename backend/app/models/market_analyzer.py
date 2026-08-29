from datetime import datetime, date
from typing import Optional, List, Dict, Any

from sqlalchemy import DateTime, Date, ForeignKey, Integer, Float, String, Text, JSON, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Stock(Base):
    """
    Stores metadata, company profile, and current quotes for Indian equities.
    """

    __tablename__ = "stocks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    symbol: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(256), nullable=False)
    exchange: Mapped[str] = mapped_column(String(10), default="NSE")
    sector: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    industry: Mapped[str] = mapped_column(String(128), default="")
    market_cap_category: Mapped[str] = mapped_column(String(32), default="Large Cap")  # Large Cap, Mid Cap, Small Cap
    market_cap_cr: Mapped[float] = mapped_column(Float, default=0.0)
    current_price: Mapped[float] = mapped_column(Float, nullable=False)
    previous_close: Mapped[float] = mapped_column(Float, nullable=False)
    open_price: Mapped[float] = mapped_column(Float, default=0.0)
    high_price: Mapped[float] = mapped_column(Float, default=0.0)
    low_price: Mapped[float] = mapped_column(Float, default=0.0)
    volume: Mapped[int] = mapped_column(Integer, default=0)
    week_52_high: Mapped[float] = mapped_column(Float, default=0.0)
    week_52_low: Mapped[float] = mapped_column(Float, default=0.0)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    fundamentals = relationship("StockFundamental", back_populates="stock", uselist=False, cascade="all, delete-orphan")
    performance_metrics = relationship("StockPerformanceMetric", back_populates="stock", uselist=False, cascade="all, delete-orphan")
    daily_prices = relationship("StockDailyPrice", back_populates="stock", cascade="all, delete-orphan")
    rankings = relationship("StockRanking", back_populates="stock", cascade="all, delete-orphan")


class StockDailyPrice(Base):
    """
    Stores historical daily OHLCV prices for stocks.
    """

    __tablename__ = "stock_daily_prices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    stock_id: Mapped[int] = mapped_column(ForeignKey("stocks.id", ondelete="CASCADE"), index=True)
    price_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    open_price: Mapped[float] = mapped_column(Float, nullable=False)
    high_price: Mapped[float] = mapped_column(Float, nullable=False)
    low_price: Mapped[float] = mapped_column(Float, nullable=False)
    close_price: Mapped[float] = mapped_column(Float, nullable=False)
    volume: Mapped[int] = mapped_column(Integer, default=0)

    stock = relationship("Stock", back_populates="daily_prices")


class StockFundamental(Base):
    """
    Stores key fundamental metrics and financial ratios.
    """

    __tablename__ = "stock_fundamentals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    stock_id: Mapped[int] = mapped_column(ForeignKey("stocks.id", ondelete="CASCADE"), unique=True, index=True)
    pe_ratio: Mapped[float] = mapped_column(Float, default=0.0)
    pb_ratio: Mapped[float] = mapped_column(Float, default=0.0)
    eps: Mapped[float] = mapped_column(Float, default=0.0)
    roe_pct: Mapped[float] = mapped_column(Float, default=0.0)
    roce_pct: Mapped[float] = mapped_column(Float, default=0.0)
    debt_to_equity: Mapped[float] = mapped_column(Float, default=0.0)
    revenue_growth_pct: Mapped[float] = mapped_column(Float, default=0.0)
    profit_growth_pct: Mapped[float] = mapped_column(Float, default=0.0)
    dividend_yield_pct: Mapped[float] = mapped_column(Float, default=0.0)
    fundamental_score: Mapped[float] = mapped_column(Float, default=50.0)  # 0 to 100
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    stock = relationship("Stock", back_populates="fundamentals")


class StockPerformanceMetric(Base):
    """
    Stores precalculated quantitative return, risk, and composite performance metrics.
    """

    __tablename__ = "stock_performance_metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    stock_id: Mapped[int] = mapped_column(ForeignKey("stocks.id", ondelete="CASCADE"), unique=True, index=True)
    return_1d: Mapped[float] = mapped_column(Float, default=0.0)
    return_1w: Mapped[float] = mapped_column(Float, default=0.0)
    return_1m: Mapped[float] = mapped_column(Float, default=0.0)
    return_3m: Mapped[float] = mapped_column(Float, default=0.0)
    return_6m: Mapped[float] = mapped_column(Float, default=0.0)
    return_1y: Mapped[float] = mapped_column(Float, default=0.0)
    cagr_3y: Mapped[float] = mapped_column(Float, default=0.0)
    cagr_5y: Mapped[float] = mapped_column(Float, default=0.0)
    volatility_annualized: Mapped[float] = mapped_column(Float, default=0.0)
    max_drawdown_pct: Mapped[float] = mapped_column(Float, default=0.0)
    sharpe_ratio: Mapped[float] = mapped_column(Float, default=0.0)
    beta: Mapped[float] = mapped_column(Float, default=1.0)
    momentum_score: Mapped[float] = mapped_column(Float, default=50.0)  # 0 to 100
    overall_performance_score: Mapped[float] = mapped_column(Float, default=50.0)  # 0 to 100
    risk_level: Mapped[str] = mapped_column(String(20), default="Medium")  # Low, Medium, High, Very High
    calculated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

    stock = relationship("Stock", back_populates="performance_metrics")


class StockRanking(Base):
    """
    Stores periodic and daily rankings for stocks by period and scoring category.
    """

    __tablename__ = "stock_rankings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    stock_id: Mapped[int] = mapped_column(ForeignKey("stocks.id", ondelete="CASCADE"), index=True)
    ranking_type: Mapped[str] = mapped_column(String(64), index=True)  # DAILY, WEEKLY, MONTHLY, SIX_MONTH, ONE_YEAR, OVERALL, RISK_ADJUSTED
    period: Mapped[str] = mapped_column(String(16), index=True)  # 1d, 1w, 1m, 3m, 6m, 1y, 3y, 5y, overall, risk_adjusted
    rank: Mapped[int] = mapped_column(Integer, nullable=False)
    previous_rank: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    rank_change: Mapped[str] = mapped_column(String(10), default="same")  # up, down, same, new
    streak_days: Mapped[int] = mapped_column(Integer, default=1)
    performance_score: Mapped[float] = mapped_column(Float, default=0.0)
    why_ranked: Mapped[str] = mapped_column(Text, default="")
    calculated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

    stock = relationship("Stock", back_populates="rankings")


class MutualFund(Base):
    """
    Stores master metadata and current NAV for Indian mutual fund schemes.
    """

    __tablename__ = "mutual_funds"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    scheme_code: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    scheme_name: Mapped[str] = mapped_column(String(256), nullable=False)
    fund_house: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(64), index=True, nullable=False)  # Large Cap, Mid Cap, Small Cap, Flexi Cap, Index Fund, ELSS, Hybrid, Debt
    sub_category: Mapped[str] = mapped_column(String(128), default="")
    plan_type: Mapped[str] = mapped_column(String(20), default="Direct")  # Direct, Regular
    option_type: Mapped[str] = mapped_column(String(20), default="Growth")  # Growth, IDCW
    current_nav: Mapped[float] = mapped_column(Float, nullable=False)
    nav_date: Mapped[date] = mapped_column(Date, nullable=False)
    aum_cr: Mapped[float] = mapped_column(Float, default=0.0)
    expense_ratio: Mapped[float] = mapped_column(Float, default=0.0)
    benchmark: Mapped[str] = mapped_column(String(128), default="")
    fund_age_years: Mapped[float] = mapped_column(Float, default=0.0)
    risk_level: Mapped[str] = mapped_column(String(32), default="Very High")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    performance_metrics = relationship("MutualFundPerformanceMetric", back_populates="fund", uselist=False, cascade="all, delete-orphan")
    nav_history = relationship("MutualFundNAV", back_populates="fund", cascade="all, delete-orphan")
    rankings = relationship("MutualFundRanking", back_populates="fund", cascade="all, delete-orphan")


class MutualFundNAV(Base):
    """
    Stores historical daily NAV records for mutual funds.
    """

    __tablename__ = "mutual_fund_navs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    fund_id: Mapped[int] = mapped_column(ForeignKey("mutual_funds.id", ondelete="CASCADE"), index=True)
    nav_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    nav: Mapped[float] = mapped_column(Float, nullable=False)

    fund = relationship("MutualFund", back_populates="nav_history")


class MutualFundPerformanceMetric(Base):
    """
    Stores precalculated return, CAGR, risk, and consistency scores for mutual funds.
    """

    __tablename__ = "mutual_fund_performance_metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    fund_id: Mapped[int] = mapped_column(ForeignKey("mutual_funds.id", ondelete="CASCADE"), unique=True, index=True)
    return_1d: Mapped[float] = mapped_column(Float, default=0.0)
    return_1w: Mapped[float] = mapped_column(Float, default=0.0)
    return_1m: Mapped[float] = mapped_column(Float, default=0.0)
    return_3m: Mapped[float] = mapped_column(Float, default=0.0)
    return_6m: Mapped[float] = mapped_column(Float, default=0.0)
    return_1y: Mapped[float] = mapped_column(Float, default=0.0)
    cagr_3y: Mapped[float] = mapped_column(Float, default=0.0)
    cagr_5y: Mapped[float] = mapped_column(Float, default=0.0)
    volatility_annualized: Mapped[float] = mapped_column(Float, default=0.0)
    max_drawdown_pct: Mapped[float] = mapped_column(Float, default=0.0)
    sharpe_ratio: Mapped[float] = mapped_column(Float, default=0.0)
    alpha: Mapped[float] = mapped_column(Float, default=0.0)
    beta: Mapped[float] = mapped_column(Float, default=1.0)
    consistency_score: Mapped[float] = mapped_column(Float, default=50.0)  # 0 to 100
    overall_performance_score: Mapped[float] = mapped_column(Float, default=50.0)  # 0 to 100
    calculated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

    fund = relationship("MutualFund", back_populates="performance_metrics")


class MutualFundRanking(Base):
    """
    Stores periodic and category-based rankings for mutual funds.
    """

    __tablename__ = "mutual_fund_rankings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    fund_id: Mapped[int] = mapped_column(ForeignKey("mutual_funds.id", ondelete="CASCADE"), index=True)
    category: Mapped[str] = mapped_column(String(64), index=True)  # Category or "All"
    ranking_type: Mapped[str] = mapped_column(String(64), index=True)  # ONE_MONTH, ONE_YEAR, THREE_YEAR, FIVE_YEAR, OVERALL, MOST_CONSISTENT, BEST_RISK_ADJUSTED
    period: Mapped[str] = mapped_column(String(32), index=True)  # 1m, 3m, 6m, 1y, 3y, 5y, overall, most_consistent, best_risk_adjusted
    rank: Mapped[int] = mapped_column(Integer, nullable=False)
    previous_rank: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    rank_change: Mapped[str] = mapped_column(String(10), default="same")  # up, down, same, new
    streak_days: Mapped[int] = mapped_column(Integer, default=1)
    performance_score: Mapped[float] = mapped_column(Float, default=0.0)
    why_ranked: Mapped[str] = mapped_column(Text, default="")
    calculated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

    fund = relationship("MutualFund", back_populates="rankings")


class MarketUpdateLog(Base):
    """
    Audit log for scheduled and manual market analysis execution runs.
    """

    __tablename__ = "market_update_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    update_type: Mapped[str] = mapped_column(String(32), default="daily_scheduled")
    status: Mapped[str] = mapped_column(String(32), default="success")  # success, failed, running
    stocks_analyzed: Mapped[int] = mapped_column(Integer, default=0)
    funds_analyzed: Mapped[int] = mapped_column(Integer, default=0)
    duration_seconds: Mapped[float] = mapped_column(Float, default=0.0)
    details: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    executed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
