"""Tenant-specific configuration management."""

from typing import Any

from pydantic import BaseModel, Field


class TenantConfig(BaseModel):
    """Configuration for a specific tenant."""

    tenant_id: str = Field(..., description="Unique tenant identifier")
    tenant_name: str = Field(..., description="Tenant display name")
    enabled: bool = Field(default=True, description="Whether tenant is active")

    # Document processing settings
    max_concurrent_documents: int = Field(default=10, ge=1, le=100, description="Max concurrent document processing")
    confidence_threshold: float = Field(default=0.85, ge=0.0, le=1.0, description="Confidence threshold")
    enable_human_review: bool = Field(default=True, description="Enable human review workflow")
    auto_approve_threshold: float = Field(default=0.95, ge=0.0, le=1.0, description="Auto-approval threshold")

    # Document type priorities
    document_type_priorities: dict[str, int] = Field(
        default_factory=lambda: {
            "id_document": 1,
            "bank_statement": 2,
            "tax_form": 2,
            "invoice": 3,
            "receipt": 4,
        },
        description="Processing priority by document type (1=highest)",
    )

    # Validation rules configuration
    validation_rules: dict[str, Any] = Field(default_factory=dict, description="Tenant-specific validation rules")

    # Integration settings
    webhook_url: str | None = Field(default=None, description="Webhook URL for completion notifications")
    callback_headers: dict[str, str] = Field(default_factory=dict, description="Custom headers for callbacks")

    # Custom metadata
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional tenant metadata")


class TenantRepository:
    """Repository for managing tenant configurations."""

    def __init__(self) -> None:
        """Initialize tenant repository."""
        # In production, this would load from Cosmos DB
        self._tenants: dict[str, TenantConfig] = {}
        self._init_default_tenant()

    def _init_default_tenant(self) -> None:
        """Initialize default tenant configuration."""
        default_tenant = TenantConfig(
            tenant_id="default",
            tenant_name="Default Tenant",
            enabled=True,
            max_concurrent_documents=10,
            confidence_threshold=0.85,
        )
        self._tenants["default"] = default_tenant

    async def get_tenant(self, tenant_id: str) -> TenantConfig | None:
        """
        Get tenant configuration by ID.

        Args:
            tenant_id: Tenant identifier

        Returns:
            Tenant configuration or None if not found
        """
        return self._tenants.get(tenant_id)

    async def create_tenant(self, config: TenantConfig) -> TenantConfig:
        """
        Create new tenant configuration.

        Args:
            config: Tenant configuration

        Returns:
            Created tenant configuration
        """
        self._tenants[config.tenant_id] = config
        return config

    async def update_tenant(self, tenant_id: str, config: TenantConfig) -> TenantConfig:
        """
        Update existing tenant configuration.

        Args:
            tenant_id: Tenant identifier
            config: Updated configuration

        Returns:
            Updated tenant configuration

        Raises:
            ValueError: If tenant not found
        """
        if tenant_id not in self._tenants:
            raise ValueError(f"Tenant {tenant_id} not found")
        self._tenants[tenant_id] = config
        return config

    async def delete_tenant(self, tenant_id: str) -> None:
        """
        Delete tenant configuration.

        Args:
            tenant_id: Tenant identifier

        Raises:
            ValueError: If tenant not found
        """
        if tenant_id not in self._tenants:
            raise ValueError(f"Tenant {tenant_id} not found")
        del self._tenants[tenant_id]

    async def list_tenants(self, enabled_only: bool = False) -> list[TenantConfig]:
        """
        List all tenant configurations.

        Args:
            enabled_only: Only return enabled tenants

        Returns:
            List of tenant configurations
        """
        tenants = list(self._tenants.values())
        if enabled_only:
            tenants = [t for t in tenants if t.enabled]
        return tenants
