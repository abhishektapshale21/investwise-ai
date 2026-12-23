from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Central application configuration, loaded from environment variables / .env.
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Database
    DATABASE_URL: str = "postgresql+psycopg2://investwise:investwise@localhost:5432/investwise"

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def normalize_postgres_url(cls, value):
        # Prisma and other hosted providers may return postgres://, which
        # SQLAlchemy 2 no longer recognizes as a dialect name.
        if isinstance(value, str) and value.startswith("postgres://"):
            return "postgresql://" + value[len("postgres://"):]
        return value

    # Auth
    SECRET_KEY: str = "dev-secret-change-me"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # CORS
    FRONTEND_ORIGIN: str = "http://localhost:5173"

    # AI
    OPENAI_API_KEY: str = ""
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    OPENAI_MODEL: str = "gpt-4o-mini"

    # Financial assumption defaults
    DEFAULT_INFLATION_RATE: float = 0.06
    DEFAULT_SAFE_WITHDRAWAL_RATE: float = 0.04

    # Market Intelligence Configuration
    MARKET_NEWS_PROVIDER: str = "rss"  # "curated", "upstox", "rss", "finnhub", "alphavantage"
    MARKET_NEWS_API_KEY: str = ""
    MARKET_DATA_PROVIDER: str = "live"
    MARKET_DATA_API_KEY: str = ""
    MARKET_CACHE_NEWS_TTL_MINUTES: int = 10
    MARKET_CACHE_SENTIMENT_TTL_MINUTES: int = 15
    MARKET_CACHE_INDICATORS_TTL_MINUTES: int = 60
    ENABLE_MARKET_SCHEDULER: bool = True

    # Stock & Mutual Fund Analyzer Configuration
    STOCK_DATA_PROVIDER: str = "yahoo"  # "yahoo", "zerodha", "curated"
    STOCK_DATA_API_KEY: str = ""
    ZERODHA_API_KEY: str = ""
    ZERODHA_API_SECRET: str = ""
    ZERODHA_ACCESS_TOKEN: str = ""
    MF_DATA_PROVIDER: str = "mfapi"  # "mfapi", "curated"
    MF_DATA_API_KEY: str = ""
    MARKET_UPDATE_HOUR: int = 19
    MARKET_UPDATE_MINUTE: int = 0
    MARKET_TIMEZONE: str = "Asia/Kolkata"


settings = Settings()
