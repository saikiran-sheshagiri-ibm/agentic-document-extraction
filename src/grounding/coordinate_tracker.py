"""Coordinate tracking utilities for document grounding."""

import logging
from typing import Any

from src.grounding.models.bounding_box import BoundingBox
from src.grounding.models.grounding_metadata import GroundingMetadata

logger = logging.getLogger(__name__)


class CoordinateTracker:
    """Utility for tracking and managing coordinates in documents."""

    def __init__(self) -> None:
        """Initialize coordinate tracker."""
        self.page_dimensions: dict[int, tuple[float, float]] = {}

    def set_page_dimensions(self, page_number: int, width: float, height: float) -> None:
        """
        Set dimensions for a page.

        Args:
            page_number: Page number
            width: Page width
            height: Page height
        """
        self.page_dimensions[page_number] = (width, height)

    def normalize_coordinates(self, bbox: BoundingBox) -> BoundingBox:
        """
        Normalize bounding box coordinates to 0-1 range.

        Args:
            bbox: Bounding box in pixel coordinates

        Returns:
            Bounding box with normalized coordinates
        """
        if bbox.coordinate_system == "normalized":
            return bbox

        if bbox.page_number not in self.page_dimensions:
            logger.warning(f"Page dimensions not set for page {bbox.page_number}")
            return bbox

        width, height = self.page_dimensions[bbox.page_number]

        return BoundingBox(
            x1=bbox.x1 / width,
            y1=bbox.y1 / height,
            x2=bbox.x2 / width,
            y2=bbox.y2 / height,
            coordinate_system="normalized",
            page_number=bbox.page_number,
        )

    def denormalize_coordinates(self, bbox: BoundingBox) -> BoundingBox:
        """
        Convert normalized coordinates back to pixels.

        Args:
            bbox: Bounding box with normalized coordinates

        Returns:
            Bounding box in pixel coordinates
        """
        if bbox.coordinate_system == "pixels":
            return bbox

        if bbox.page_number not in self.page_dimensions:
            logger.warning(f"Page dimensions not set for page {bbox.page_number}")
            return bbox

        width, height = self.page_dimensions[bbox.page_number]

        return BoundingBox(
            x1=bbox.x1 * width,
            y1=bbox.y1 * height,
            x2=bbox.x2 * width,
            y2=bbox.y2 * height,
            coordinate_system="pixels",
            page_number=bbox.page_number,
        )

    def merge_bounding_boxes(self, boxes: list[BoundingBox]) -> BoundingBox | None:
        """
        Merge multiple bounding boxes into one encompassing box.

        Args:
            boxes: List of bounding boxes

        Returns:
            Merged bounding box or None if list is empty
        """
        if not boxes:
            return None

        # All boxes should be on the same page
        page_number = boxes[0].page_number
        if not all(b.page_number == page_number for b in boxes):
            logger.warning("Cannot merge bounding boxes from different pages")
            return None

        min_x1 = min(b.x1 for b in boxes)
        min_y1 = min(b.y1 for b in boxes)
        max_x2 = max(b.x2 for b in boxes)
        max_y2 = max(b.y2 for b in boxes)

        return BoundingBox(
            x1=min_x1,
            y1=min_y1,
            x2=max_x2,
            y2=max_y2,
            coordinate_system=boxes[0].coordinate_system,
            page_number=page_number,
        )

    def find_nearby_boxes(
        self, reference_box: BoundingBox, candidates: list[BoundingBox], max_distance: float = 50.0
    ) -> list[BoundingBox]:
        """
        Find bounding boxes near a reference box.

        Args:
            reference_box: Reference bounding box
            candidates: Candidate bounding boxes
            max_distance: Maximum distance threshold

        Returns:
            List of nearby bounding boxes
        """
        ref_center = reference_box.center
        nearby = []

        for candidate in candidates:
            if candidate.page_number != reference_box.page_number:
                continue

            cand_center = candidate.center
            distance = ((ref_center[0] - cand_center[0]) ** 2 + (ref_center[1] - cand_center[1]) ** 2) ** 0.5

            if distance <= max_distance:
                nearby.append(candidate)

        return nearby

    def create_grounding_metadata(
        self,
        page_number: int,
        bounding_box: BoundingBox,
        source_text: str | None = None,
        confidence: float = 1.0,
        **kwargs: Any,
    ) -> GroundingMetadata:
        """
        Create grounding metadata for an extraction.

        Args:
            page_number: Page number
            bounding_box: Bounding box
            source_text: Source text
            confidence: Confidence score
            **kwargs: Additional metadata fields

        Returns:
            GroundingMetadata instance
        """
        return GroundingMetadata(
            page_number=page_number,
            bounding_box=bounding_box,
            source_text=source_text,
            confidence=confidence,
            **kwargs,
        )
