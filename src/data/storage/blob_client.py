"""Azure Blob Storage client for document management."""

import logging
from io import BytesIO
from typing import BinaryIO

from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient, BlobClient, ContainerClient
from azure.storage.blob import ContentSettings

from src.config.settings import get_settings

logger = logging.getLogger(__name__)


class BlobStorageClient:
    """Client for Azure Blob Storage operations."""

    def __init__(self) -> None:
        """Initialize blob storage client."""
        self.settings = get_settings()
        self._service_client: BlobServiceClient | None = None

    def _get_service_client(self) -> BlobServiceClient:
        """
        Get or create blob service client.

        Returns:
            BlobServiceClient instance
        """
        if self._service_client is None:
            if self.settings.storage_connection_string:
                self._service_client = BlobServiceClient.from_connection_string(
                    self.settings.storage_connection_string
                )
            else:
                # Use managed identity
                credential = DefaultAzureCredential()
                account_url = f"https://{self.settings.storage_account_name}.blob.core.windows.net"
                self._service_client = BlobServiceClient(account_url=account_url, credential=credential)

            logger.info("Blob storage client initialized")

        return self._service_client

    def get_container_client(self, container_name: str) -> ContainerClient:
        """
        Get container client.

        Args:
            container_name: Name of the container

        Returns:
            ContainerClient instance
        """
        service_client = self._get_service_client()
        return service_client.get_container_client(container_name)

    def get_blob_client(self, container_name: str, blob_name: str) -> BlobClient:
        """
        Get blob client.

        Args:
            container_name: Name of the container
            blob_name: Name of the blob

        Returns:
            BlobClient instance
        """
        service_client = self._get_service_client()
        return service_client.get_blob_client(container=container_name, blob=blob_name)

    async def upload_blob(
        self,
        container_name: str,
        blob_name: str,
        data: bytes | BinaryIO,
        content_type: str = "application/octet-stream",
        metadata: dict[str, str] | None = None,
        overwrite: bool = False,
    ) -> str:
        """
        Upload a blob to storage.

        Args:
            container_name: Container name
            blob_name: Blob name
            data: Data to upload
            content_type: MIME type of the content
            metadata: Optional metadata
            overwrite: Whether to overwrite existing blob

        Returns:
            Blob URL
        """
        blob_client = self.get_blob_client(container_name, blob_name)

        content_settings = ContentSettings(content_type=content_type)

        blob_client.upload_blob(
            data,
            content_settings=content_settings,
            metadata=metadata or {},
            overwrite=overwrite,
        )

        logger.info(f"Uploaded blob: {container_name}/{blob_name}")
        return blob_client.url

    async def download_blob(self, container_name: str, blob_name: str) -> bytes:
        """
        Download a blob from storage.

        Args:
            container_name: Container name
            blob_name: Blob name

        Returns:
            Blob data as bytes
        """
        blob_client = self.get_blob_client(container_name, blob_name)

        stream = BytesIO()
        blob_client.download_blob().readinto(stream)
        data = stream.getvalue()

        logger.info(f"Downloaded blob: {container_name}/{blob_name}")
        return data

    async def download_blob_to_stream(self, container_name: str, blob_name: str, stream: BinaryIO) -> None:
        """
        Download a blob to a stream.

        Args:
            container_name: Container name
            blob_name: Blob name
            stream: Stream to write data to
        """
        blob_client = self.get_blob_client(container_name, blob_name)
        blob_client.download_blob().readinto(stream)

        logger.info(f"Downloaded blob to stream: {container_name}/{blob_name}")

    async def delete_blob(self, container_name: str, blob_name: str) -> None:
        """
        Delete a blob from storage.

        Args:
            container_name: Container name
            blob_name: Blob name
        """
        blob_client = self.get_blob_client(container_name, blob_name)
        blob_client.delete_blob()

        logger.info(f"Deleted blob: {container_name}/{blob_name}")

    async def blob_exists(self, container_name: str, blob_name: str) -> bool:
        """
        Check if a blob exists.

        Args:
            container_name: Container name
            blob_name: Blob name

        Returns:
            True if blob exists
        """
        blob_client = self.get_blob_client(container_name, blob_name)
        return blob_client.exists()

    async def list_blobs(self, container_name: str, prefix: str | None = None) -> list[str]:
        """
        List blobs in a container.

        Args:
            container_name: Container name
            prefix: Optional prefix filter

        Returns:
            List of blob names
        """
        container_client = self.get_container_client(container_name)
        blob_list = container_client.list_blobs(name_starts_with=prefix)

        blobs = [blob.name for blob in blob_list]
        logger.info(f"Found {len(blobs)} blobs in {container_name}")
        return blobs

    async def get_blob_properties(self, container_name: str, blob_name: str) -> dict[str, any]:
        """
        Get blob properties.

        Args:
            container_name: Container name
            blob_name: Blob name

        Returns:
            Blob properties dictionary
        """
        blob_client = self.get_blob_client(container_name, blob_name)
        properties = blob_client.get_blob_properties()

        return {
            "name": blob_name,
            "size": properties.size,
            "content_type": properties.content_settings.content_type,
            "last_modified": properties.last_modified,
            "metadata": properties.metadata,
        }


# Singleton instance
_blob_client: BlobStorageClient | None = None


def get_blob_storage_client() -> BlobStorageClient:
    """
    Get singleton blob storage client instance.

    Returns:
        BlobStorageClient instance
    """
    global _blob_client
    if _blob_client is None:
        _blob_client = BlobStorageClient()
    return _blob_client
