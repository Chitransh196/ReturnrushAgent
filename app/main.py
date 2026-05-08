from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from contextlib import asynccontextmanager
from app.database import create_tables
from app.routes import auth, public, capture, dashboard
from app.routes import spin
from app.jobs.scheduler import start_scheduler, stop_scheduler
from app.config import get_settings
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("ReturnRush starting up...")
    create_tables()
    start_scheduler()
    yield
    stop_scheduler()
    logger.info("ReturnRush shut down.")


app = FastAPI(
    title="ReturnRush",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

app.include_router(auth.router)
app.include_router(public.router)
app.include_router(capture.router)
app.include_router(dashboard.router)
app.include_router(spin.router)


@app.get("/")
def root():
    return RedirectResponse(url="/auth/login")

@app.get("/health")
def health():
    return {"status": "ok"}
