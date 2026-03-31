"""Bounding box model for coordinate tracking."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class BoundingBox(BaseModel):
    """Bounding box coordinates for a region in a document."""

    x1: float = Field(..., description="Left X coordinate")
    y1: float = Field(..., description="Top Y coordinate")
    x2: float = Field(..., description="Right X coordinate")
    y2: float = Field(..., description="Bottom Y coordinate")
    coordinate_system: Literal["normalized", "pixels"] = Field(
        default="pixels", description="Coordinate system type"
    )
    page_number: int = Field(..., ge=1, description="Page number (1-indexed)")

    @field_validator("x1", "x2", "y1", "y2")
    @classmethod
    def validate_coordinates(cls, v: float) -> float:
        """Validate coordinates are non-negative."""
        if v < 0:
            raise ValueError("Coordinates must be non-negative")
        return v

    @property
    def width(self) -> float:
        """Calculate bounding box width."""
        return abs(self.x2 - self.x1)

    @property
    def height(self) -> float:
        """Calculate bounding box height."""
        return abs(self.y2 - self.y1)

    @property
    def area(self) -> float:
        """Calculate bounding box area."""
        return self.width * self.height

    @property
    def center(self) -> tuple[float, float]:
        """Calculate center point of bounding box."""
        center_x = (self.x1 + self.x2) / 2
        center_y = (self.y1 + self.y2) / 2
        return (center_x, center_y)

    def to_list(self) -> list[float]:
        """
        Convert to list format [x1, y1, x2, y2].

        Returns:
            List of coordinates
        """
        return [self.x1, self.y1, self.x2, self.y2]

    def contains_point(self, x: float, y: float) -> bool:
        """
        Check if a point is inside the bounding box.

        Args:
            x: X coordinate
            y: Y coordinate

        Returns:
            True if point is inside
        """
        return self.x1 <= x <= self.x2 and self.y1 <= y <= self.y2

    def intersects(self, other: "BoundingBox") -> bool:
        """
        Check if this bounding box intersects with another.

        Args:
            other: Another bounding box

        Returns:
            True if boxes intersect
        """
        return not (
            self.x2 < other.x1 or self.x1 > other.x2 or self.y2 < other.y1 or self.y1 > other.y2
        )

    def intersection_area(self, other: "BoundingBox") -> float:
        """
        Calculate intersection area with another bounding box.

        Args:
            other: Another bounding box

        Returns:
            Intersection area
        """
        if not self.intersects(other):
            return 0.0

        x_overlap = min(self.x2, other.x2) - max(self.x1, other.x1)
        y_overlap = min(self.y2, other.y2) - max(self.y1, other.y1)

        return x_overlap * y_overlap

    def iou(self, other: "BoundingBox") -> float:
        """
        Calculate Intersection over Union (IoU) with another bounding box.

        Args:
            other: Another bounding box

        Returns:
            IoU score (0-1)
        """
        intersection = self.intersection_area(other)
        union = self.area + other.area - intersection

        if union == 0:
            return 0.0

        return intersection / union

    @classmethod
    def from_list(cls, coords: list[float], page_number: int = 1, coordinate_system: str = "pixels") -> "BoundingBox":
        """
        Create bounding box from coordinate list.

        Args:
            coords: List of coordinates [x1, y1, x2, y2]
            page_number: Page number
            coordinate_system: Coordinate system type

        Returns:
            BoundingBox instance
        """
        if len(coords) != 4:
            raise ValueError("Coordinate list must have exactly 4 elements")

        return cls(
            x1=coords[0],
            y1=coords[1],
            x2=coords[2],
            y2=coords[3],
            page_number=page_number,
            coordinate_system=coordinate_system,  # type: ignore
        )
