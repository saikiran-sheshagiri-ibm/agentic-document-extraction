"""Repository for audit logs in Cosmos DB."""

import logging
from datetime import datetime
from uuid import uuid4

from src.data.cosmos.client import get_cosmos_client
from src.data.cosmos.models.audit_log import AuditLog

logger = logging.getLogger(__name__)


class AuditRepository:
    """Repository for managing audit logs."""

    def __init__(self) -> None:
        """Initialize audit repository."""
        self.cosmos_client = get_cosmos_client()
        self.container_name = "audit_logs"

    async def create(self, audit_log: AuditLog) -> AuditLog:
        """
        Create a new audit log entry.

        Args:
            audit_log: Audit log to create

        Returns:
            Created audit log
        """
        container = self.cosmos_client.get_container(self.container_name)

        # Ensure ID is set
        if not audit_log.id:
            audit_log.id = f"audit-{uuid4()}"

        item_dict = audit_log.model_dump(mode="json")
        created_item = container.create_item(body=item_dict)

        logger.debug(f"Created audit log: {audit_log.id}")
        return AuditLog(**created_item)

    async def list_by_tenant(
        self,
        tenant_id: str,
        event_type: str | None = None,
        event_category: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        limit: int = 100,
    ) -> list[AuditLog]:
        """
        List audit logs for a tenant.

        Args:
            tenant_id: Tenant ID
            event_type: Optional event type filter
            event_category: Optional event category filter
            start_date: Optional start date filter
            end_date: Optional end date filter
            limit: Maximum number of results

        Returns:
            List of audit logs
        """
        container = self.cosmos_client.get_container(self.container_name)

        query = "SELECT * FROM c WHERE c.tenantId = @tenantId"
        parameters = [{"name": "@tenantId", "value": tenant_id}]

        if event_type:
            query += " AND c.event_type = @eventType"
            parameters.append({"name": "@eventType", "value": event_type})

        if event_category:
            query += " AND c.event_category = @eventCategory"
            parameters.append({"name": "@eventCategory", "value": event_category})

        if start_date:
            query += " AND c.timestamp >= @startDate"
            parameters.append({"name": "@startDate", "value": start_date.isoformat()})

        if end_date:
            query += " AND c.timestamp <= @endDate"
            parameters.append({"name": "@endDate", "value": end_date.isoformat()})

        query += " ORDER BY c.timestamp DESC"

        items = container.query_items(
            query=query,
            parameters=parameters,
            partition_key=tenant_id,
            max_item_count=limit,
        )

        logs = [AuditLog(**item) for item in items]
        logger.debug(f"Found {len(logs)} audit logs for tenant {tenant_id}")
        return logs

    async def list_by_document(
        self,
        document_id: str,
        tenant_id: str,
        limit: int = 100,
    ) -> list[AuditLog]:
        """
        List audit logs for a specific document.

        Args:
            document_id: Document ID
            tenant_id: Tenant ID
            limit: Maximum number of results

        Returns:
            List of audit logs
        """
        container = self.cosmos_client.get_container(self.container_name)

        query = "SELECT * FROM c WHERE c.tenantId = @tenantId AND c.document_id = @documentId ORDER BY c.timestamp DESC"
        parameters = [
            {"name": "@tenantId", "value": tenant_id},
            {"name": "@documentId", "value": document_id},
        ]

        items = container.query_items(
            query=query,
            parameters=parameters,
            partition_key=tenant_id,
            max_item_count=limit,
        )

        logs = [AuditLog(**item) for item in items]
        logger.debug(f"Found {len(logs)} audit logs for document {document_id}")
        return logs
