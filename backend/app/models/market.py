from datetime import datetime
from typing import Optional, List, Dict, Any

from sqlalchemy import DateTime, ForeignKey, Integer, Float, String, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class MarketNews(Base):
    """
    Stores normalized financial and market news articles from supported news providers.
    """

    __tablename__ = "market_news"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    provider: Mapped[str] = mapped_column(String(50), default="curated", index=True)
    external_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, index=True)
    headline: Mapped[str] = mapped_column(String(512), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String(100), nullable=False)
    url: Mapped[str] = mapped_column(String(1024), default="")
    published_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    category: Mapped[str] = mapped_column(String(50), default="Market", index=True)
    sector: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)
    related_instruments: Mapped[List[str]] = mapped_column(JSON, default=list)
    importance_score: Mapped[int] = mapped_column(Integer, default=50)
    impact_level: Mapped[str] = mapped_column(String(20), default="Medium")  # Low, Medium, High, Critical
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    sentiment = relationship("NewsSentiment", back_populates="news", uselist=False, cascade="all, delete-orphan")


class NewsSentiment(Base):
    """
    Stores financial sentiment analysis results for news articles.
    """

    __tablename__ = "news_sentiments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    news_id: Mapped[Optional[int]] = mapped_column(ForeignKey("market_news.id", ondelete="CASCADE"), nullable=True)
    article_hash: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    sentiment_label: Mapped[str] = mapped_column(String(20), nullable=False)  # Very Positive, Positive, Neutral, Negative, Very Negative
    sentiment_score: Mapped[float] = mapped_column(Float, nullable=False)  # -1.0 to +1.0
    confidence: Mapped[float] = mapped_column(Float, default=0.8)
    model_name: Mapped[str] = mapped_column(String(50), default="finbert-lexicon-v1")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    news = relationship("MarketNews", back_populates="sentiment")


class MarketSentimentSnapshot(Base):
    """
    Stores periodic snapshots of aggregated market sentiment and macroeconomic regimes.
    """

    __tablename__ = "market_sentiment_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    overall_sentiment: Mapped[str] = mapped_column(String(50), nullable=False)  # e.g. Cautiously Positive
    sentiment_score: Mapped[float] = mapped_column(Float, nullable=False)  # -1.0 to +1.0
    confidence: Mapped[float] = mapped_column(Float, default=0.8)
    market_regime: Mapped[str] = mapped_column(String(50), default="Neutral")  # Strong Bullish, Bullish, Neutral, Cautiously Bullish, Cautiously Bearish, Bearish, High Volatility
    market_risk_level: Mapped[str] = mapped_column(String(20), default="Medium")  # Low, Medium, High, Very High
    positive_factors: Mapped[List[str]] = mapped_column(JSON, default=list)
    negative_factors: Mapped[List[str]] = mapped_column(JSON, default=list)
    top_positive_themes: Mapped[List[str]] = mapped_column(JSON, default=list)
    top_negative_themes: Mapped[List[str]] = mapped_column(JSON, default=list)
    major_risks: Mapped[List[str]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)


class SectorSentiment(Base):
    """
    Stores sentiment and momentum statistics per industry sector.
    """

    __tablename__ = "sector_sentiments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    sector_name: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    sentiment_label: Mapped[str] = mapped_column(String(20), nullable=False)
    sentiment_score: Mapped[float] = mapped_column(Float, nullable=False)
    article_count: Mapped[int] = mapped_column(Integer, default=0)
    top_drivers: Mapped[List[str]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)


class PortfolioNewsImpact(Base):
    """
    Stores computed news impacts on specific asset classes and user portfolios.
    """

    __tablename__ = "portfolio_news_impacts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    news_id: Mapped[Optional[int]] = mapped_column(ForeignKey("market_news.id", ondelete="SET NULL"), nullable=True)
    affected_assets: Mapped[List[str]] = mapped_column(JSON, default=list)
    affected_sectors: Mapped[List[str]] = mapped_column(JSON, default=list)
    portfolio_relevance: Mapped[str] = mapped_column(String(20), default="Medium")  # High, Medium, Low
    impact_direction: Mapped[str] = mapped_column(String(20), default="neutral")  # positive, negative, neutral
    confidence: Mapped[float] = mapped_column(Float, default=0.75)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
