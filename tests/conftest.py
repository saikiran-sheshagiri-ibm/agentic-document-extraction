"""Pytest configuration and fixtures."""

import pytest
from typing import AsyncGenerator, Generator
from unittest.mock import Mock

from src.config.settings import Settings


@pytest.fixture
def mock_settings() -> Settings:
    """
    Mock settings for testing.

    Returns:
        Settings instance with test configuration
    """
    return Settings(
        environment="testing",
        log_level="DEBUG",
        default_tenant_id="test-tenant",
        azure_tenant_id="test-tenant-id",
        azure_client_id="test-client-id",
        cosmos_endpoint="https://test.documents.azure.com:443/",
        cosmos_database="test-db",
        storage_account_name="teststorage",
        document_intelligence_endpoint="https://test.api.cognitive.microsoft.com/",
        azure_openai_endpoint="https://test.openai.azure.com/",
    )


@pytest.fixture
def mock_cosmos_client() -> Generator[Mock, None, None]:
    """
    Mock Cosmos DB client.

    Yields:
        Mock client
    """
    client = Mock()
    yield client


@pytest.fixture
def mock_blob_client() -> Generator[Mock, None, None]:
    """
    Mock Blob Storage client.

    Yields:
        Mock client
    """
    client = Mock()
    yield client


@pytest.fixture
def sample_document_data() -> dict[str, any]:
    """
    Sample document data for testing.

    Returns:
        Document data dictionary
    """
    return {
        "id": "doc-123",
        "tenantId": "test-tenant",
        "document_name": "test.pdf",
        "blob_path": "test-tenant/doc-123/test.pdf",
        "content_type": "application/pdf",
        "file_size_bytes": 1024,
        "status": "uploaded",
    }


@pytest.fixture
def sample_extraction_data() -> dict[str, any]:
    """
    Sample extraction result data for testing.

    Returns:
        Extraction result dictionary
    """
    return {
        "id": "extraction-123",
        "tenantId": "test-tenant",
        "document_id": "doc-123",
        "document_type": "passport",
        "document_name": "test.pdf",
        "status": "success",
        "fields": [],
        "confidence_score": 0.95,
        "processing_time_ms": 1500,
    }
