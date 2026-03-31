"""Document record model for Cosmos DB."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class DocumentRecord(BaseModel):
    """Record of a document stored in Cosmos DB."""

    # Cosmos DB fields
    id: str = Field(..., description="Unique document ID")
    tenantId: str = Field(..., description="Tenant ID (partition key)")

    # Document metadata
    document_name: str = Field(..., description="Original document filename")
    blob_path: str = Field(..., description="Path to blob storage")
    content_type: str = Field(default="application/pdf", description="MIME type")
    file_size_bytes: int = Field(..., ge=0, description="File size in bytes")
    page_count: int | None = Field(default=None, ge=1, description="Number of pages")

    # Classification
    document_type: str | None = Field(default=None, description="Classified document type")
    classification_confidence: float | None = Field(default=None, ge=0.0, le=1.0, description="Classification confidence")

    # Processing status
    status: Literal["uploaded", "processing", "completed", "failed", "review_required"] = Field(
        default="uploaded", description="Processing status"
    )
    workflow_id: str | None = Field(default=None, description="Durable task workflow instance ID")

    # Timestamps
    uploaded_at: datetime = Field(default_factory=datetime.utcnow, description="Upload timestamp")
    processing_started_at: datetime | None = Field(default=None, description="Processing start timestamp")
    processing_completed_at: datetime | None = Field(default=None, description="Processing completion timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")

    # Additional metadata
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    tags: list[str] = Field(default_factory=list, description="Document tags")

    # Error handling
    error_message: str | None = Field(default=None, description="Error message if processing failed")
    retry_count: int = Field(default=0, ge=0, description="Number of retry attempts")

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "id": "doc-123456",
                "tenantId": "tenant-001",
                "document_name": "passport.pdf",
                "blob_path": "documents/tenant-001/doc-123456.pdf",
                "content_type": "application/pdf",
                "file_size_bytes": 524288,
                "page_count": 2,
                "document_type": "passport",
                "classification_confidence": 0.95,
                "status": "completed",
                "workflow_id": "workflow-789",
                "uploaded_at": "2024-01-15T10:00:00Z",
                "processing_completed_at": "2024-01-15T10:00:05Z",
                "metadata": {"language": "en"},
                "tags": ["kyc", "identity"],
            }
        }
