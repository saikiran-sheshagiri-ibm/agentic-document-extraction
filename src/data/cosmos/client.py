"""Cosmos DB client configuration and connection management."""

import logging
from typing import Any

from azure.cosmos import CosmosClient, DatabaseProxy, ContainerProxy, PartitionKey
from azure.cosmos.exceptions import CosmosResourceNotFoundError
from azure.identity import DefaultAzureCredential

from src.config.settings import get_settings

logger = logging.getLogger(__name__)


class CosmosDBClient:
    """Wrapper for Azure Cosmos DB client with connection management."""

    def __init__(self) -> None:
        """Initialize Cosmos DB client."""
        self.settings = get_settings()
        self._client: CosmosClient | None = None
        self._database: DatabaseProxy | None = None
        self._containers: dict[str, ContainerProxy] = {}

    def _get_client(self) -> CosmosClient:
        """
        Get or create Cosmos DB client.

        Returns:
            CosmosClient instance
        """
        if self._client is None:
            if self.settings.cosmos_use_managed_identity:
                credential = DefaultAzureCredential()
                self._client = CosmosClient(
                    url=self.settings.cosmos_endpoint,
                    credential=credential,
                )
            else:
                self._client = CosmosClient(
                    url=self.settings.cosmos_endpoint,
                    credential=self.settings.cosmos_key,
                )
            logger.info("Cosmos DB client initialized")

        return self._client

    def _get_database(self) -> DatabaseProxy:
        """
        Get or create database proxy.

        Returns:
            DatabaseProxy instance
        """
        if self._database is None:
            client = self._get_client()
            self._database = client.get_database_client(self.settings.cosmos_database)
            logger.info(f"Connected to database: {self.settings.cosmos_database}")

        return self._database

    def get_container(self, container_name: str) -> ContainerProxy:
        """
        Get container proxy for a specific container.

        Args:
            container_name: Name of the container

        Returns:
            ContainerProxy instance
        """
        if container_name not in self._containers:
            database = self._get_database()
            self._containers[container_name] = database.get_container_client(container_name)
            logger.info(f"Connected to container: {container_name}")

        return self._containers[container_name]

    async def create_database_if_not_exists(self) -> DatabaseProxy:
        """
        Create database if it doesn't exist.

        Returns:
            DatabaseProxy instance
        """
        client = self._get_client()
        database = client.create_database_if_not_exists(id=self.settings.cosmos_database)
        self._database = database
        logger.info(f"Database {self.settings.cosmos_database} ready")
        return database

    async def create_container_if_not_exists(
        self,
        container_name: str,
        partition_key_path: str = "/tenantId",
        default_ttl: int | None = None,
    ) -> ContainerProxy:
        """
        Create container if it doesn't exist.

        Args:
            container_name: Name of the container
            partition_key_path: Partition key path (default: /tenantId)
            default_ttl: Default time-to-live in seconds (None = no expiration)

        Returns:
            ContainerProxy instance
        """
        database = self._get_database()

        container_definition = {
            "id": container_name,
            "partitionKey": {"paths": [partition_key_path], "kind": "Hash"},
        }

        if default_ttl is not None:
            container_definition["defaultTtl"] = default_ttl

        container = database.create_container_if_not_exists(
            id=container_name,
            partition_key=PartitionKey(path=partition_key_path),
        )

        self._containers[container_name] = container
        logger.info(f"Container {container_name} ready")
        return container

    async def initialize_schema(self) -> None:
        """Initialize database schema with required containers."""
        await self.create_database_if_not_exists()

        # Create containers
        await self.create_container_if_not_exists("documents", partition_key_path="/tenantId")
        await self.create_container_if_not_exists("extraction_results", partition_key_path="/tenantId")
        await self.create_container_if_not_exists("tenants", partition_key_path="/id")
        await self.create_container_if_not_exists("audit_logs", partition_key_path="/tenantId", default_ttl=7776000)  # 90 days

        logger.info("Cosmos DB schema initialized")

    def close(self) -> None:
        """Close Cosmos DB client connection."""
        if self._client:
            # Cosmos SDK doesn't have explicit close method
            self._client = None
            self._database = None
            self._containers.clear()
            logger.info("Cosmos DB client closed")


# Singleton instance
_cosmos_client: CosmosDBClient | None = None


def get_cosmos_client() -> CosmosDBClient:
    """
    Get singleton Cosmos DB client instance.

    Returns:
        CosmosDBClient instance
    """
    global _cosmos_client
    if _cosmos_client is None:
        _cosmos_client = CosmosDBClient()
    return _cosmos_client
