"""Grounding metadata model for extraction traceability."""

from typing import Any

from pydantic import BaseModel, Field

from src.grounding.models.bounding_box import BoundingBox


class GroundingMetadata(BaseModel):
    """Metadata for grounding extracted data to source document."""

    page_number: int = Field(..., ge=1, description="Source page number (1-indexed)")
    bounding_box: BoundingBox = Field(..., description="Bounding box coordinates")
    source_text: str | None = Field(default=None, description="Original text from document")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Extraction confidence score")

    # OCR/Vision metadata
    ocr_engine: str | None = Field(default=None, description="OCR engine used")
    ocr_confidence: float | None = Field(default=None, ge=0.0, le=1.0, description="OCR confidence")

    # Additional context
    surrounding_text: str | None = Field(default=None, description="Text surrounding the extracted value")
    visual_features: dict[str, Any] = Field(default_factory=dict, description="Visual features (bold, italic, etc.)")
    page_context: dict[str, Any] = Field(default_factory=dict, description="Page-level context")


class ExtractionProvenance(BaseModel):
    """Complete provenance information for an extraction."""

    field_name: str = Field(..., description="Name of the extracted field")
    extracted_value: Any = Field(..., description="Extracted value")
    data_type: str = Field(..., description="Data type of extracted value")

    # Grounding
    grounding: GroundingMetadata = Field(..., description="Grounding metadata")

    # Processing chain
    extraction_method: str = Field(..., description="Method used for extraction (OCR, AI, hybrid)")
    ai_model: str | None = Field(default=None, description="AI model used (if applicable)")
    processing_timestamp: str = Field(..., description="When extraction occurred")

    # Validation
    validation_status: str = Field(default="not_validated", description="Validation status")
    validation_errors: list[str] = Field(default_factory=list, description="Validation errors")

    # Transformations
    transformations: list[str] = Field(
        default_factory=list, description="List of transformations applied"
    )
    original_value: Any | None = Field(default=None, description="Original value before transformations")

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "field_name": "full_name",
                "extracted_value": "John Doe",
                "data_type": "string",
                "grounding": {
                    "page_number": 1,
                    "bounding_box": {
                        "x1": 100.0,
                        "y1": 200.0,
                        "x2": 300.0,
                        "y2": 250.0,
                        "coordinate_system": "pixels",
                        "page_number": 1,
                    },
                    "source_text": "John Doe",
                    "confidence": 0.98,
                },
                "extraction_method": "AI",
                "ai_model": "gpt-4o",
                "processing_timestamp": "2024-01-15T10:00:05Z",
                "validation_status": "validated",
            }
        }
