"""Source linking utilities for tracing extractions back to documents."""

import logging
from typing import Any

from src.grounding.models.bounding_box import BoundingBox
from src.grounding.models.grounding_metadata import ExtractionProvenance, GroundingMetadata

logger = logging.getLogger(__name__)


class SourceLinker:
    """Utility for linking extracted data back to source documents."""

    def __init__(self) -> None:
        """Initialize source linker."""
        pass

    def create_provenance(
        self,
        field_name: str,
        extracted_value: Any,
        data_type: str,
        grounding: GroundingMetadata,
        extraction_method: str,
        ai_model: str | None = None,
        original_value: Any | None = None,
        transformations: list[str] | None = None,
    ) -> ExtractionProvenance:
        """
        Create complete provenance information for an extraction.

        Args:
            field_name: Name of extracted field
            extracted_value: Extracted value
            data_type: Data type
            grounding: Grounding metadata
            extraction_method: Extraction method
            ai_model: AI model used
            original_value: Original value before transformations
            transformations: List of transformations applied

        Returns:
            ExtractionProvenance instance
        """
        from datetime import datetime

        return ExtractionProvenance(
            field_name=field_name,
            extracted_value=extracted_value,
            data_type=data_type,
            grounding=grounding,
            extraction_method=extraction_method,
            ai_model=ai_model,
            processing_timestamp=datetime.utcnow().isoformat(),
            original_value=original_value,
            transformations=transformations or [],
        )

    def link_to_source(
        self,
        document_id: str,
        page_number: int,
        bounding_box: BoundingBox,
        blob_path: str,
    ) -> dict[str, Any]:
        """
        Create a source link reference.

        Args:
            document_id: Document identifier
            page_number: Page number
            bounding_box: Bounding box coordinates
            blob_path: Path to source document in blob storage

        Returns:
            Source link dictionary
        """
        return {
            "document_id": document_id,
            "page_number": page_number,
            "bounding_box": bounding_box.to_list(),
            "coordinate_system": bounding_box.coordinate_system,
            "blob_path": blob_path,
            "source_type": "document",
        }

    def generate_citation(
        self,
        document_name: str,
        page_number: int,
        bounding_box: BoundingBox,
        source_text: str | None = None,
    ) -> str:
        """
        Generate a human-readable citation for an extraction.

        Args:
            document_name: Document filename
            page_number: Page number
            bounding_box: Bounding box
            source_text: Original source text

        Returns:
            Citation string
        """
        citation = f"{document_name}, page {page_number}"

        if source_text:
            # Truncate long text
            display_text = source_text if len(source_text) <= 50 else source_text[:47] + "..."
            citation += f', "{display_text}"'

        # Add coordinate reference
        center = bounding_box.center
        citation += f" (at position {center[0]:.0f}, {center[1]:.0f})"

        return citation

    def validate_grounding(self, grounding: GroundingMetadata) -> tuple[bool, list[str]]:
        """
        Validate grounding metadata completeness.

        Args:
            grounding: Grounding metadata to validate

        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []

        if grounding.page_number < 1:
            errors.append("Page number must be at least 1")

        if grounding.confidence < 0.0 or grounding.confidence > 1.0:
            errors.append("Confidence must be between 0.0 and 1.0")

        bbox = grounding.bounding_box
        if bbox.width <= 0 or bbox.height <= 0:
            errors.append("Bounding box must have positive width and height")

        if not grounding.source_text and grounding.confidence < 0.5:
            errors.append("Low confidence extraction should have source text for verification")

        is_valid = len(errors) == 0
        return is_valid, errors

    def compare_groundings(
        self, grounding1: GroundingMetadata, grounding2: GroundingMetadata
    ) -> dict[str, Any]:
        """
        Compare two grounding metadata objects.

        Args:
            grounding1: First grounding metadata
            grounding2: Second grounding metadata

        Returns:
            Comparison results dictionary
        """
        same_page = grounding1.page_number == grounding2.page_number
        bbox_iou = grounding1.bounding_box.iou(grounding2.bounding_box) if same_page else 0.0

        return {
            "same_page": same_page,
            "page_numbers": [grounding1.page_number, grounding2.page_number],
            "bounding_box_iou": bbox_iou,
            "overlapping": bbox_iou > 0.1,
            "confidence_delta": abs(grounding1.confidence - grounding2.confidence),
            "text_match": grounding1.source_text == grounding2.source_text
            if grounding1.source_text and grounding2.source_text
            else None,
        }
