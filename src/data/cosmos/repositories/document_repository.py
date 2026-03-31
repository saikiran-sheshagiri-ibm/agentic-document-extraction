"""Repository for document records in Cosmos DB."""

import logging
from typing import Any
from uuid import uuid4

from azure.cosmos.exceptions import CosmosResourceNotFoundError

from src.data.cosmos.client import get_cosmos_client
from src.data.cosmos.models.document_record import DocumentRecord

logger = logging.getLogger(__name__)


class DocumentRepository:
    """Repository for managing document records."""

    def __init__(self) -> None:
        """Initialize document repository."""
        self.cosmos_client = get_cosmos_client()
        self.container_name = "documents"

    async def create(self, document: DocumentRecord) -> DocumentRecord:
        """
        Create a new document record.

        Args:
            document: Document record to create

        Returns:
            Created document record
        """
        container = self.cosmos_client.get_container(self.container_name)

        # Ensure ID is set
        if not document.id:
            document.id = f"doc-{uuid4()}"

        item_dict = document.model_dump(mode="json")
        created_item = container.create_item(body=item_dict)

        logger.info(f"Created document record: {document.id}")
        return DocumentRecord(**created_item)

    async def get(self, document_id: str, tenant_id: str) -> DocumentRecord | None:
        """
        Get document record by ID.

        Args:
            document_id: Document ID
            tenant_id: Tenant ID (partition key)

        Returns:
            Document record or None if not found
        """
        container = self.cosmos_client.get_container(self.container_name)

        try:
            item = container.read_item(item=document_id, partition_key=tenant_id)
            return DocumentRecord(**item)
        except CosmosResourceNotFoundError:
            logger.warning(f"Document not found: {document_id}")
            return None

    async def update(self, document: DocumentRecord) -> DocumentRecord:
        """
        Update existing document record.

        Args:
            document: Document record to update

        Returns:
            Updated document record
        """
        container = self.cosmos_client.get_container(self.container_name)

        item_dict = document.model_dump(mode="json")
        updated_item = container.replace_item(item=document.id, body=item_dict)

        logger.info(f"Updated document record: {document.id}")
        return DocumentRecord(**updated_item)

    async def delete(self, document_id: str, tenant_id: str) -> None:
        """
        Delete document record.

        Args:
            document_id: Document ID
            tenant_id: Tenant ID (partition key)
        """
        container = self.cosmos_client.get_container(self.container_name)

        try:
            container.delete_item(item=document_id, partition_key=tenant_id)
            logger.info(f"Deleted document record: {document_id}")
        except CosmosResourceNotFoundError:
            logger.warning(f"Document not found for deletion: {document_id}")

    async def list_by_tenant(
        self,
        tenant_id: str,
        status: str | None = None,
        limit: int = 100,
    ) -> list[DocumentRecord]:
        """
        List documents for a tenant.

        Args:
            tenant_id: Tenant ID
            status: Optional status filter
            limit: Maximum number of results

        Returns:
            List of document records
        """
        container = self.cosmos_client.get_container(self.container_name)

        query = "SELECT * FROM c WHERE c.tenantId = @tenantId"
        parameters = [{"name": "@tenantId", "value": tenant_id}]

        if status:
            query += " AND c.status = @status"
            parameters.append({"name": "@status", "value": status})

        query += " ORDER BY c.uploaded_at DESC"

        items = container.query_items(
            query=query,
            parameters=parameters,
            partition_key=tenant_id,
            max_item_count=limit,
        )

        documents = [DocumentRecord(**item) for item in items]
        logger.info(f"Found {len(documents)} documents for tenant {tenant_id}")
        return documents

    async def update_status(
        self,
        document_id: str,
        tenant_id: str,
        status: str,
        error_message: str | None = None,
    ) -> DocumentRecord | None:
        """
        Update document status.

        Args:
            document_id: Document ID
            tenant_id: Tenant ID
            status: New status
            error_message: Optional error message

        Returns:
            Updated document or None if not found
        """
        document = await self.get(document_id, tenant_id)
        if not document:
            return None

        document.status = status  # type: ignore
        if error_message:
            document.error_message = error_message

        return await self.update(document)
