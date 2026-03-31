"""Extraction result model for Cosmos DB."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class ExtractedField(BaseModel):
    """Individual extracted field with grounding information."""

    field_name: str = Field(..., description="Name of the extracted field")
    value: Any = Field(..., description="Extracted value")
    data_type: str = Field(..., description="Data type (string, number, date, etc.)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Extraction confidence")

    # Grounding metadata
    page_number: int = Field(..., ge=1, description="Source page number")
    bounding_box: list[float] = Field(..., description="Bounding box coordinates [x1, y1, x2, y2]")
    source_text: str | None = Field(default=None, description="Original text from document")

    # Validation
    is_valid: bool = Field(default=True, description="Whether field passed validation")
    validation_errors: list[str] = Field(default_factory=list, description="Validation error messages")


class ValidationResult(BaseModel):
    """Validation result for extracted data."""

    rule_name: str = Field(..., description="Name of validation rule")
    field_name: str = Field(..., description="Field that was validated")
    passed: bool = Field(..., description="Whether validation passed")
    error_message: str | None = Field(default=None, description="Error message if failed")
    severity: Literal["error", "warning", "info"] = Field(default="error", description="Severity level")


class ExtractionResult(BaseModel):
    """Complete extraction result for a document."""

    # Cosmos DB fields
    id: str = Field(..., description="Unique extraction result ID")
    tenantId: str = Field(..., description="Tenant ID (partition key)")
    document_id: str = Field(..., description="Source document ID")

    # Document information
    document_type: str = Field(..., description="Type of document")
    document_name: str = Field(..., description="Document filename")

    # Extraction results
    status: Literal["success", "partial", "failed", "review_required"] = Field(
        ..., description="Extraction status"
    )
    fields: list[ExtractedField] = Field(default_factory=list, description="Extracted fields")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Overall confidence score")

    # Validation
    validation_results: list[ValidationResult] = Field(default_factory=list, description="Validation results")
    validation_passed: bool = Field(default=True, description="Whether all validations passed")

    # Processing metadata
    processing_time_ms: int = Field(..., ge=0, description="Processing time in milliseconds")
    model_used: str | None = Field(default=None, description="AI model used for extraction")
    workflow_id: str | None = Field(default=None, description="Workflow instance ID")

    # Timestamps
    extracted_at: datetime = Field(default_factory=datetime.utcnow, description="Extraction timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")

    # Additional data
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    raw_response: dict[str, Any] | None = Field(default=None, description="Raw AI service response")

    # Human review
    requires_review: bool = Field(default=False, description="Whether human review is required")
    review_notes: str | None = Field(default=None, description="Notes from human review")
    reviewed_by: str | None = Field(default=None, description="Reviewer identifier")
    reviewed_at: datetime | None = Field(default=None, description="Review timestamp")

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "id": "extraction-123456",
                "tenantId": "tenant-001",
                "document_id": "doc-123456",
                "document_type": "passport",
                "document_name": "passport.pdf",
                "status": "success",
                "fields": [
                    {
                        "field_name": "full_name",
                        "value": "John Doe",
                        "data_type": "string",
                        "confidence": 0.98,
                        "page_number": 1,
                        "bounding_box": [100, 200, 300, 250],
                        "source_text": "John Doe",
                    }
                ],
                "confidence_score": 0.95,
                "validation_passed": True,
                "processing_time_ms": 2500,
                "model_used": "gpt-4o",
                "extracted_at": "2024-01-15T10:00:05Z",
            }
        }
