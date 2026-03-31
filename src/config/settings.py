"""Application configuration settings."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Main application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application Settings
    environment: Literal["development", "staging", "production"] = "development"
    log_level: str = "INFO"
    default_tenant_id: str = "default"

    # Azure Authentication
    azure_tenant_id: str = Field(..., description="Azure AD Tenant ID")
    azure_client_id: str = Field(..., description="Azure AD Client ID")
    azure_client_secret: str = Field(default="", description="Azure AD Client Secret")

    # Cosmos DB
    cosmos_endpoint: str = Field(..., description="Cosmos DB endpoint URL")
    cosmos_database: str = Field(default="fsi-documents", description="Cosmos DB database name")
    cosmos_key: str = Field(default="", description="Cosmos DB access key")
    cosmos_use_managed_identity: bool = Field(default=False, description="Use managed identity for Cosmos DB")

    # Azure Storage
    storage_account_name: str = Field(..., description="Storage account name")
    storage_connection_string: str = Field(default="", description="Storage connection string")
    storage_container_documents: str = Field(default="documents", description="Container for raw documents")
    storage_container_processed: str = Field(default="processed", description="Container for processed documents")
    storage_queue_ingestion: str = Field(default="document-ingestion", description="Queue for document ingestion")

    # Document Intelligence
    document_intelligence_endpoint: str = Field(..., description="Document Intelligence endpoint")
    document_intelligence_key: str = Field(default="", description="Document Intelligence API key")
    document_intelligence_use_managed_identity: bool = Field(
        default=False, description="Use managed identity for Document Intelligence"
    )

    # Azure OpenAI
    azure_openai_endpoint: str = Field(..., description="Azure OpenAI endpoint")
    azure_openai_key: str = Field(default="", description="Azure OpenAI API key")
    azure_openai_deployment: str = Field(default="gpt-4o", description="Azure OpenAI deployment name")
    azure_openai_api_version: str = Field(default="2024-02-01", description="Azure OpenAI API version")
    azure_openai_use_managed_identity: bool = Field(
        default=False, description="Use managed identity for Azure OpenAI"
    )

    # Service Bus (Optional)
    service_bus_connection_string: str = Field(default="", description="Service Bus connection string")
    service_bus_queue_name: str = Field(default="document-processing", description="Service Bus queue name")

    # Application Insights
    applicationinsights_connection_string: str = Field(default="", description="Application Insights connection string")

    # Processing Configuration
    max_batch_size: int = Field(default=10000, ge=1, le=100000, description="Maximum batch size for processing")
    default_confidence_threshold: float = Field(
        default=0.85, ge=0.0, le=1.0, description="Default confidence threshold for extractions"
    )
    max_retry_attempts: int = Field(default=3, ge=1, le=10, description="Maximum retry attempts for failed operations")
    processing_timeout_seconds: int = Field(
        default=300, ge=10, le=3600, description="Processing timeout in seconds"
    )

    # Feature Flags
    enable_semantic_kernel: bool = Field(default=False, description="Enable Semantic Kernel integration")
    enable_human_in_loop: bool = Field(default=True, description="Enable human-in-the-loop review")
    enable_cross_doc_validation: bool = Field(default=True, description="Enable cross-document validation")

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        v_upper = v.upper()
        if v_upper not in valid_levels:
            raise ValueError(f"Log level must be one of {valid_levels}")
        return v_upper

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.environment == "development"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
