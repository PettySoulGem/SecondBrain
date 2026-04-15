"""
Flight & Hotel Deal Scanner
Run with: uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from database import engine
from models import Base
from routers import deals, routes, stats
from scheduler import start_scheduler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create all tables on startup (idempotent; Alembic handles future migrations)
    Base.metadata.create_all(bind=engine)
    log.info("Database tables ready")

    # Start the background polling scheduler
    start_scheduler()
    log.info("Application started — dashboard at http://localhost:8000")

    yield

    # Shutdown
    from scheduler import scheduler
    scheduler.shutdown(wait=False)
    log.info("Scheduler shut down")


app = FastAPI(
    title="Flight & Hotel Deal Scanner",
    description="Personal deal scanner for mistake fares and hotel deals",
    version="1.0.0",
    lifespan=lifespan,
)

# API routers
app.include_router(deals.router)
app.include_router(routes.router)
app.include_router(stats.router)

# Serve the single-page dashboard at /
# Must be mounted last so API routes take precedence
app.mount("/", StaticFiles(directory="static", html=True), name="static")
