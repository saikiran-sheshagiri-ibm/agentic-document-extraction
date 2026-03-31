"""Extraction results endpoints."""

import logging
from fastapi import APIRouter, HTTPException

from src.data.cosmos.models.extraction_result import ExtractionResult
from src.data.cosmos.repositories.extraction_result_repository import ExtractionResultRepository

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/{extraction_id}", response_model=ExtractionResult)
async def get_extraction_result(extraction_id: str, tenant_id: str) -> ExtractionResult:
    """
    Get extraction result by ID.

    Args:
        extraction_id: Extraction result identifier
        tenant_id: Tenant identifier

    Returns:
        Extraction result
    """
    repo = ExtractionResultRepository()
    result = await repo.get(extraction_id, tenant_id)

    if not result:
        raise HTTPException(status_code=404, detail="Extraction result not found")

    return result


@router.get("/document/{document_id}", response_model=ExtractionResult)
async def get_extraction_by_document(document_id: str, tenant_id: str) -> ExtractionResult:
    """
    Get extraction result by document ID.

    Args:
        document_id: Document identifier
        tenant_id: Tenant identifier

    Returns:
        Extraction result
    """
    repo = ExtractionResultRepository()
    result = await repo.get_by_document_id(document_id, tenant_id)

    if not result:
        raise HTTPException(status_code=404, detail="Extraction result not found for document")

    return result


@router.get("/", response_model=list[ExtractionResult])
async def list_extractions(
    tenant_id: str,
    status: str | None = None,
    requires_review: bool | None = None,
    limit: int = 100,
) -> list[ExtractionResult]:
    """
    List extraction results for a tenant.

    Args:
        tenant_id: Tenant identifier
        status: Filter by status
        requires_review: Filter by review requirement
        limit: Maximum results

    Returns:
        List of extraction results
    """
    repo = ExtractionResultRepository()
    results = await repo.list_by_tenant(
        tenant_id=tenant_id,
        status=status,
        requires_review=requires_review,
        limit=limit,
    )

    return results
