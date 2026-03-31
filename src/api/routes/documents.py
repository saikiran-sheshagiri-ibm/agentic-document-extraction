"""Document management endpoints."""

import logging
from typing import Annotated

from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from pydantic import BaseModel

from src.ingestion.blob_handler import BlobHandler
from src.data.cosmos.models.document_record import DocumentRecord

logger = logging.getLogger(__name__)

router = APIRouter()


class DocumentUploadResponse(BaseModel):
    """Response for document upload."""

    document_id: str
    message: str
    status: str


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    tenant_id: str = Form(...),
) -> DocumentUploadResponse:
    """
    Upload a document for processing.

    Args:
        file: Document file
        tenant_id: Tenant identifier

    Returns:
        Upload response
    """
    try:
        # Read file data
        file_data = await file.read()

        # Upload using blob handler
        blob_handler = BlobHandler()
        document = await blob_handler.upload_document(
            file_data=file_data,
            filename=file.filename or "document",
            tenant_id=tenant_id,
            content_type=file.content_type or "application/octet-stream",
        )

        return DocumentUploadResponse(
            document_id=document.id,
            message="Document uploaded successfully",
            status="uploaded",
        )

    except Exception as e:
        logger.error(f"Document upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{document_id}", response_model=DocumentRecord)
async def get_document(document_id: str, tenant_id: str) -> DocumentRecord:
    """
    Get document metadata.

    Args:
        document_id: Document identifier
        tenant_id: Tenant identifier

    Returns:
        Document record
    """
    from src.data.cosmos.repositories.document_repository import DocumentRepository

    repo = DocumentRepository()
    document = await repo.get(document_id, tenant_id)

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    return document


@router.delete("/{document_id}")
async def delete_document(document_id: str, tenant_id: str) -> dict[str, str]:
    """
    Delete a document.

    Args:
        document_id: Document identifier
        tenant_id: Tenant identifier

    Returns:
        Deletion confirmation
    """
    try:
        blob_handler = BlobHandler()
        await blob_handler.delete_document(document_id, tenant_id)

        return {"message": "Document deleted successfully", "document_id": document_id}

    except Exception as e:
        logger.error(f"Document deletion failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
