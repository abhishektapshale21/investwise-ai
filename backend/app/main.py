from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from contextlib import asynccontextmanager
from app.core.config import settings
from app.api import (
    auth,
    profile,
    goals,
    financial_plan,
    simulator,
    ai,
    market_intelligence,
    stocks,
    mutual_funds,
    market_analyzer,
    metrics,
)
from app.services.market_intelligence import market_scheduler
from app.jobs.daily_market_update import run_daily_market_update


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    if settings.ENABLE_MARKET_SCHEDULER:
        market_scheduler.start()
    try:
        await run_daily_market_update(update_type="system_startup")
    except Exception:
        pass
    yield
    # Shutdown
    if settings.ENABLE_MARKET_SCHEDULER:
        market_scheduler.shutdown()


app = FastAPI(
    title="InvestWise AI API",
    description=(
        "Personalized investment recommendation and financial planning API. "
        "All numerical recommendations are produced by a deterministic financial engine; "
        "the AI layer only explains them. Educational use only — not licensed financial advice."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

_cors_origins = [
    origin.strip().rstrip("/")
    for origin in settings.FRONTEND_ORIGIN.split(",")
    if origin.strip()
]
for _local in ("http://localhost:5173", "http://127.0.0.1:5173"):
    if _local not in _cors_origins:
        _cors_origins.append(_local)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(goals.router)
app.include_router(financial_plan.router)
app.include_router(simulator.router)
app.include_router(ai.router)
app.include_router(market_intelligence.router)
app.include_router(stocks.router)
app.include_router(mutual_funds.router)
app.include_router(market_analyzer.router)
app.include_router(metrics.router)


@app.get("/")
def root():
    return {"status": "ok", "service": "InvestWise AI API"}


@app.get("/api/health")
def health():
    return {"status": "healthy"}
