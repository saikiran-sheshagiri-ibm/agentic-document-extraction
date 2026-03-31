"""Blob storage handler for document ingestion."""

import logging
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from src.data.storage.blob_client import get_blob_storage_client
from src.data.cosmos.repositories.document_repository import DocumentRepository
from src.data.cosmos.models.document_record import DocumentRecord
from src.config.settings import get_settings

logger = logging.getLogger(__name__)


class BlobHandler:
    """Handler for blob storage operations during document ingestion."""

    def __init__(self) -> None:
        """Initialize blob handler."""
        self.blob_client = get_blob_storage_client()
        self.document_repo = DocumentRepository()
        self.settings = get_settings()

    async def upload_document(
        self,
        file_data: bytes,
        filename: str,
        tenant_id: str,
        content_type: str = "application/pdf",
        metadata: dict[str, str] | None = None,
    ) -> DocumentRecord:
        """
        Upload a document to blob storage and create record.

        Args:
            file_data: Document file data
            filename: Original filename
            tenant_id: Tenant ID
            content_type: MIME type
            metadata: Optional metadata

        Returns:
            Created document record
        """
        # Generate document ID
        document_id = f"doc-{uuid4()}"

        # Create blob path: documents/{tenant_id}/{document_id}/{filename}
        blob_name = f"{tenant_id}/{document_id}/{filename}"

        # Upload to blob storage
        await self.blob_client.upload_blob(
            container_name=self.settings.storage_container_documents,
            blob_name=blob_name,
            data=file_data,
            content_type=content_type,
            metadata=metadata or {},
            overwrite=False,
        )

        # Create document record
        document = DocumentRecord(
            id=document_id,
            tenantId=tenant_id,
            document_name=filename,
            blob_path=blob_name,
            content_type=content_type,
            file_size_bytes=len(file_data),
            status="uploaded",
        )

        # Save to Cosmos DB
        created_document = await self.document_repo.create(document)

        logger.info(f"Uploaded document: {document_id} for tenant {tenant_id}")
        return created_document

    async def download_document(self, document_id: str, tenant_id: str) -> bytes:
        """
        Download a document from blob storage.

        Args:
            document_id: Document ID
            tenant_id: Tenant ID

        Returns:
            Document data
        """
        # Get document record
        document = await self.document_repo.get(document_id, tenant_id)
        if not document:
            raise ValueError(f"Document not found: {document_id}")

        # Download from blob storage
        data = await self.blob_client.download_blob(
            container_name=self.settings.storage_container_documents,
            blob_name=document.blob_path,
        )

        logger.info(f"Downloaded document: {document_id}")
        return data

    async def delete_document(self, document_id: str, tenant_id: str) -> None:
        """
        Delete a document from blob storage and database.

        Args:
            document_id: Document ID
            tenant_id: Tenant ID
        """
        # Get document record
        document = await self.document_repo.get(document_id, tenant_id)
        if not document:
            logger.warning(f"Document not found for deletion: {document_id}")
            return

        # Delete from blob storage
        await self.blob_client.delete_blob(
            container_name=self.settings.storage_container_documents,
            blob_name=document.blob_path,
        )

        # Delete from database
        await self.document_repo.delete(document_id, tenant_id)

        logger.info(f"Deleted document: {document_id}")
