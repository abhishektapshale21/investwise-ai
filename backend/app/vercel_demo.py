"""Serverless entrypoint for the Vercel demo; local Docker entrypoint stays unchanged."""
import os
import shutil
from contextlib import asynccontextmanager
from pathlib import Path

# Never expose the development JWT secret or connect to a local database in production.
if os.environ.get("VERCEL"):
    if not os.environ.get("DATABASE_URL") or not os.environ.get("SECRET_KEY") or os.environ["SECRET_KEY"] == "dev-secret-change-me":
        raise RuntimeError("Configure a dedicated DATABASE_URL and generated SECRET_KEY in Vercel.")
    os.environ["ENABLE_MARKET_SCHEDULER"] = "false"

from app.main import app
from app.services import metrics_service

@asynccontextmanager
async def serverless_lifespan(_app):
    # Vercel Functions should not rely on a permanent background scheduler.
    yield

app.router.lifespan_context = serverless_lifespan

# Function bundles are read-only. Keep generated demo metrics in ephemeral storage;
# the database still holds the evaluation records.
if os.environ.get("VERCEL"):
    source = metrics_service.METRICS_FILE_PATH
    destination = Path("/tmp/investwise-model-metrics.json")
    if source.exists() and not destination.exists():
        shutil.copyfile(source, destination)
    metrics_service.METRICS_FILE_PATH = destination
