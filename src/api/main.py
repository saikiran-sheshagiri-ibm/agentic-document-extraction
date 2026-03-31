"""Main FastAPI application."""

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.config.settings import get_settings
from src.observability.telemetry import setup_logging, setup_telemetry
from src.observability.metrics import setup_metrics
from src.api.routes import documents, extractions, workflows, health

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """
    Application lifespan events.

    Args:
        app: FastAPI application

    Yields:
        None
    """
    # Startup
    settings = get_settings()
    setup_logging(settings.log_level)
    setup_telemetry()
    setup_metrics()

    logger.info(f"Starting application in {settings.environment} environment")

    yield

    # Shutdown
    logger.info("Shutting down application")


app = FastAPI(
    title="Agentic Document Extraction API",
    description="AI-powered document extraction platform for financial services",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/health", tags=["Health"])
app.include_router(documents.router, prefix="/api/v1/documents", tags=["Documents"])
app.include_router(extractions.router, prefix="/api/v1/extractions", tags=["Extractions"])
app.include_router(workflows.router, prefix="/api/v1/workflows", tags=["Workflows"])


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint."""
    return {
        "name": "Agentic Document Extraction API",
        "version": "0.1.0",
        "status": "running",
    }


@app.exception_handler(Exception)
async def global_exception_handler(request: Any, exc: Exception) -> JSONResponse:
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)},
    )


from typing import Any
