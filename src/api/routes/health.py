"""Health check endpoints."""

import logging
from fastapi import APIRouter

from src.observability.health_check import get_health_checker, SystemHealth

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/", response_model=SystemHealth)
async def health_check() -> SystemHealth:
    """
    Comprehensive health check.

    Returns:
        System health status
    """
    health_checker = get_health_checker()
    return await health_checker.check_overall_health()


@router.get("/readiness")
async def readiness_check() -> dict[str, bool]:
    """
    Readiness probe for Kubernetes.

    Returns:
        Readiness status
    """
    health_checker = get_health_checker()
    is_ready = await health_checker.check_readiness()
    return {"ready": is_ready}


@router.get("/liveness")
async def liveness_check() -> dict[str, bool]:
    """
    Liveness probe for Kubernetes.

    Returns:
        Liveness status
    """
    health_checker = get_health_checker()
    is_alive = await health_checker.check_liveness()
    return {"alive": is_alive}
