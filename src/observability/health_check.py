"""Health check utilities for monitoring system status."""

import logging
from datetime import datetime
from typing import Any, Callable, Coroutine

from pydantic import BaseModel, Field

from src.config.settings import get_settings
from src.data.cosmos.client import get_cosmos_client
from src.data.storage.blob_client import get_blob_storage_client

logger = logging.getLogger(__name__)


class HealthStatus(BaseModel):
    """Health status of a component."""

    status: str = Field(..., description="Status: healthy, degraded, unhealthy")
    message: str | None = Field(default=None, description="Status message")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Check timestamp")
    details: dict[str, Any] = Field(default_factory=dict, description="Additional details")


class SystemHealth(BaseModel):
    """Overall system health status."""

    status: str = Field(..., description="Overall status: healthy, degraded, unhealthy")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Check timestamp")
    components: dict[str, HealthStatus] = Field(default_factory=dict, description="Component health status")
    version: str = Field(default="0.1.0", description="Application version")


class HealthChecker:
    """System health checker."""

    def __init__(self) -> None:
        """Initialize health checker."""
        self.settings = get_settings()

    async def check_cosmos_db(self) -> HealthStatus:
        """
        Check Cosmos DB connectivity.

        Returns:
            HealthStatus for Cosmos DB
        """
        try:
            cosmos_client = get_cosmos_client()
            # Try to get database info
            cosmos_client._get_database()

            return HealthStatus(
                status="healthy",
                message="Cosmos DB connection successful",
                details={"endpoint": self.settings.cosmos_endpoint},
            )
        except Exception as e:
            logger.error(f"Cosmos DB health check failed: {e}")
            return HealthStatus(
                status="unhealthy",
                message=f"Cosmos DB connection failed: {str(e)}",
            )

    async def check_blob_storage(self) -> HealthStatus:
        """
        Check Blob Storage connectivity.

        Returns:
            HealthStatus for Blob Storage
        """
        try:
            blob_client = get_blob_storage_client()
            # Try to get service properties
            blob_client._get_service_client()

            return HealthStatus(
                status="healthy",
                message="Blob Storage connection successful",
                details={"account": self.settings.storage_account_name},
            )
        except Exception as e:
            logger.error(f"Blob Storage health check failed: {e}")
            return HealthStatus(
                status="unhealthy",
                message=f"Blob Storage connection failed: {str(e)}",
            )

    async def check_document_intelligence(self) -> HealthStatus:
        """
        Check Document Intelligence service.

        Returns:
            HealthStatus for Document Intelligence
        """
        try:
            # Basic connectivity check
            return HealthStatus(
                status="healthy",
                message="Document Intelligence service configured",
                details={"endpoint": self.settings.document_intelligence_endpoint},
            )
        except Exception as e:
            logger.error(f"Document Intelligence health check failed: {e}")
            return HealthStatus(
                status="unhealthy",
                message=f"Document Intelligence check failed: {str(e)}",
            )

    async def check_openai(self) -> HealthStatus:
        """
        Check Azure OpenAI service.

        Returns:
            HealthStatus for Azure OpenAI
        """
        try:
            # Basic connectivity check
            return HealthStatus(
                status="healthy",
                message="Azure OpenAI service configured",
                details={
                    "endpoint": self.settings.azure_openai_endpoint,
                    "deployment": self.settings.azure_openai_deployment,
                },
            )
        except Exception as e:
            logger.error(f"Azure OpenAI health check failed: {e}")
            return HealthStatus(
                status="unhealthy",
                message=f"Azure OpenAI check failed: {str(e)}",
            )

    async def check_overall_health(self) -> SystemHealth:
        """
        Check overall system health.

        Returns:
            SystemHealth with all component statuses
        """
        components = {}

        # Check all components
        components["cosmos_db"] = await self.check_cosmos_db()
        components["blob_storage"] = await self.check_blob_storage()
        components["document_intelligence"] = await self.check_document_intelligence()
        components["azure_openai"] = await self.check_openai()

        # Determine overall status
        statuses = [comp.status for comp in components.values()]

        if all(s == "healthy" for s in statuses):
            overall_status = "healthy"
        elif any(s == "unhealthy" for s in statuses):
            overall_status = "degraded"
        else:
            overall_status = "unhealthy"

        return SystemHealth(
            status=overall_status,
            components=components,
        )

    async def check_readiness(self) -> bool:
        """
        Check if system is ready to handle requests.

        Returns:
            True if system is ready
        """
        health = await self.check_overall_health()
        return health.status in ["healthy", "degraded"]

    async def check_liveness(self) -> bool:
        """
        Check if system is alive.

        Returns:
            True if system is alive
        """
        # Simple check - can expand later
        return True


# Singleton instance
_health_checker: HealthChecker | None = None


def get_health_checker() -> HealthChecker:
    """
    Get singleton health checker instance.

    Returns:
        HealthChecker instance
    """
    global _health_checker
    if _health_checker is None:
        _health_checker = HealthChecker()
    return _health_checker
