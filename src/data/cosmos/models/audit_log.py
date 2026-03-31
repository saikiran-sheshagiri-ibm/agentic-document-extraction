"""Audit log model for Cosmos DB."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class AuditLog(BaseModel):
    """Audit log entry for tracking system activities."""

    # Cosmos DB fields
    id: str = Field(..., description="Unique audit log ID")
    tenantId: str = Field(..., description="Tenant ID (partition key)")

    # Event information
    event_type: Literal[
        "document_uploaded",
        "document_classified",
        "extraction_started",
        "extraction_completed",
        "extraction_failed",
        "validation_performed",
        "human_review_requested",
        "human_review_completed",
        "workflow_started",
        "workflow_completed",
        "configuration_changed",
        "user_action",
    ] = Field(..., description="Type of event")

    event_category: Literal["document", "extraction", "validation", "workflow", "configuration", "user"] = Field(
        ..., description="Event category"
    )

    # Entity references
    document_id: str | None = Field(default=None, description="Related document ID")
    extraction_id: str | None = Field(default=None, description="Related extraction result ID")
    workflow_id: str | None = Field(default=None, description="Related workflow ID")
    user_id: str | None = Field(default=None, description="User who triggered the event")

    # Event details
    action: str = Field(..., description="Action performed")
    status: Literal["success", "failure", "pending"] = Field(..., description="Action status")
    message: str | None = Field(default=None, description="Human-readable message")

    # Data
    previous_value: dict[str, Any] | None = Field(default=None, description="Previous value (for changes)")
    new_value: dict[str, Any] | None = Field(default=None, description="New value (for changes)")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional event metadata")

    # Context
    ip_address: str | None = Field(default=None, description="IP address of requestor")
    user_agent: str | None = Field(default=None, description="User agent string")
    session_id: str | None = Field(default=None, description="Session identifier")

    # Timestamp
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Event timestamp")
    ttl: int | None = Field(default=7776000, description="Time-to-live in seconds (90 days default)")

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "id": "audit-123456",
                "tenantId": "tenant-001",
                "event_type": "extraction_completed",
                "event_category": "extraction",
                "document_id": "doc-123456",
                "extraction_id": "extraction-123456",
                "workflow_id": "workflow-789",
                "user_id": "system",
                "action": "Document extraction completed successfully",
                "status": "success",
                "message": "Extracted 15 fields from passport document",
                "metadata": {"confidence": 0.95, "processing_time_ms": 2500},
                "timestamp": "2024-01-15T10:00:05Z",
            }
        }
