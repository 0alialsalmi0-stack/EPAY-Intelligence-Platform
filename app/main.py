
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI

from app.api.v1.endpoints.groundwater import router as groundwater_router
from app.api.v1.endpoints.data_catalog import router as data_catalog_router
from app.api.v1.endpoints.evidence import router as evidence_router
from app.api.v1.endpoints.lineage import router as lineage_router
from app.api.v1.endpoints.ingestion import router as ingestion_router
from app.api.v1.endpoints.acquisition import router as acquisition_router
from app.api.v1.endpoints.acquired_assets import router as acquired_assets_router
from app.api.v1.endpoints.provider_search import router as provider_search_router

from app.core.config import settings
from app.core.database import init_db
from app.modules.provider_setup import configure_default_providers


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    configure_default_providers()
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    description=(
        "Environmental, water, agriculture "
        "and climate risk intelligence for Yemen."
    ),
    version=settings.PROJECT_VERSION,
    lifespan=lifespan,
)


app.include_router(
    groundwater_router,
    prefix=settings.API_V1_PREFIX,
)

app.include_router(
    data_catalog_router,
    prefix=settings.API_V1_PREFIX,
)

app.include_router(
    evidence_router,
    prefix=settings.API_V1_PREFIX,
)

app.include_router(
    lineage_router,
    prefix=settings.API_V1_PREFIX,
)

app.include_router(
    ingestion_router,
    prefix=settings.API_V1_PREFIX,
)

app.include_router(
    acquisition_router,
    prefix=settings.API_V1_PREFIX,
)

app.include_router(
    acquired_assets_router,
    prefix=settings.API_V1_PREFIX,
)

app.include_router(
    provider_search_router,
    prefix=settings.API_V1_PREFIX,
)


@app.get("/")
def home():
    return {
        "platform": "EPAY",
        "name": settings.PROJECT_NAME,
        "version": settings.PROJECT_VERSION,
        "status": "initializing",
        "message": "EPAY API is running.",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": "EPAY API",
    }
