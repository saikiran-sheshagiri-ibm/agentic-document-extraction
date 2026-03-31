"""Repository for extraction results in Cosmos DB."""

import logging
from uuid import uuid4

from azure.cosmos.exceptions import CosmosResourceNotFoundError

from src.data.cosmos.client import get_cosmos_client
from src.data.cosmos.models.extraction_result import ExtractionResult

logger = logging.getLogger(__name__)


class ExtractionResultRepository:
    """Repository for managing extraction results."""

    def __init__(self) -> None:
        """Initialize extraction result repository."""
        self.cosmos_client = get_cosmos_client()
        self.container_name = "extraction_results"

    async def create(self, result: ExtractionResult) -> ExtractionResult:
        """
        Create a new extraction result.

        Args:
            result: Extraction result to create

        Returns:
            Created extraction result
        """
        container = self.cosmos_client.get_container(self.container_name)

        # Ensure ID is set
        if not result.id:
            result.id = f"extraction-{uuid4()}"

        item_dict = result.model_dump(mode="json")
        created_item = container.create_item(body=item_dict)

        logger.info(f"Created extraction result: {result.id}")
        return ExtractionResult(**created_item)

    async def get(self, extraction_id: str, tenant_id: str) -> ExtractionResult | None:
        """
        Get extraction result by ID.

        Args:
            extraction_id: Extraction result ID
            tenant_id: Tenant ID (partition key)

        Returns:
            Extraction result or None if not found
        """
        container = self.cosmos_client.get_container(self.container_name)

        try:
            item = container.read_item(item=extraction_id, partition_key=tenant_id)
            return ExtractionResult(**item)
        except CosmosResourceNotFoundError:
            logger.warning(f"Extraction result not found: {extraction_id}")
            return None

    async def get_by_document_id(self, document_id: str, tenant_id: str) -> ExtractionResult | None:
        """
        Get extraction result by document ID.

        Args:
            document_id: Document ID
            tenant_id: Tenant ID

        Returns:
            Extraction result or None if not found
        """
        container = self.cosmos_client.get_container(self.container_name)

        query = "SELECT * FROM c WHERE c.document_id = @documentId AND c.tenantId = @tenantId"
        parameters = [
            {"name": "@documentId", "value": document_id},
            {"name": "@tenantId", "value": tenant_id},
        ]

        items = list(
            container.query_items(
                query=query,
                parameters=parameters,
                partition_key=tenant_id,
                max_item_count=1,
            )
        )

        if items:
            return ExtractionResult(**items[0])
        return None

    async def update(self, result: ExtractionResult) -> ExtractionResult:
        """
        Update existing extraction result.

        Args:
            result: Extraction result to update

        Returns:
            Updated extraction result
        """
        container = self.cosmos_client.get_container(self.container_name)

        item_dict = result.model_dump(mode="json")
        updated_item = container.replace_item(item=result.id, body=item_dict)

        logger.info(f"Updated extraction result: {result.id}")
        return ExtractionResult(**updated_item)

    async def list_by_tenant(
        self,
        tenant_id: str,
        status: str | None = None,
        requires_review: bool | None = None,
        limit: int = 100,
    ) -> list[ExtractionResult]:
        """
        List extraction results for a tenant.

        Args:
            tenant_id: Tenant ID
            status: Optional status filter
            requires_review: Optional filter for review requirement
            limit: Maximum number of results

        Returns:
            List of extraction results
        """
        container = self.cosmos_client.get_container(self.container_name)

        query = "SELECT * FROM c WHERE c.tenantId = @tenantId"
        parameters = [{"name": "@tenantId", "value": tenant_id}]

        if status:
            query += " AND c.status = @status"
            parameters.append({"name": "@status", "value": status})

        if requires_review is not None:
            query += " AND c.requires_review = @requiresReview"
            parameters.append({"name": "@requiresReview", "value": requires_review})

        query += " ORDER BY c.extracted_at DESC"

        items = container.query_items(
            query=query,
            parameters=parameters,
            partition_key=tenant_id,
            max_item_count=limit,
        )

        results = [ExtractionResult(**item) for item in items]
        logger.info(f"Found {len(results)} extraction results for tenant {tenant_id}")
        return results

    async def mark_for_review(
        self,
        extraction_id: str,
        tenant_id: str,
        review_notes: str | None = None,
    ) -> ExtractionResult | None:
        """
        Mark extraction result for human review.

        Args:
            extraction_id: Extraction result ID
            tenant_id: Tenant ID
            review_notes: Optional review notes

        Returns:
            Updated extraction result or None if not found
        """
        result = await self.get(extraction_id, tenant_id)
        if not result:
            return None

        result.requires_review = True
        result.status = "review_required"
        if review_notes:
            result.review_notes = review_notes

        return await self.update(result)
