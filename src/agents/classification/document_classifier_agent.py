"""Document classification agent."""

import logging
from typing import Any

from pydantic import BaseModel, Field

from src.agents.base_agent import BaseAgent
from src.openai_services.client import get_azure_openai_client
from src.config.rules.routing_rules import DocumentType

logger = logging.getLogger(__name__)


class ClassificationInput(BaseModel):
    """Input for document classification."""

    request_id: str
    tenant_id: str
    document_id: str
    document_text: str
    document_name: str | None = None


class ClassificationOutput(BaseModel):
    """Output from document classification."""

    request_id: str
    document_id: str
    document_type: DocumentType
    confidence: float = Field(..., ge=0.0, le=1.0)
    reasoning: str | None = None
    success: bool = True
    error_message: str | None = None


class DocumentClassifierAgent(BaseAgent[ClassificationInput, ClassificationOutput]):
    """Agent for classifying documents by type."""

    DOCUMENT_TYPES = [
        "passport",
        "drivers_license",
        "national_id",
        "bank_statement",
        "utility_bill",
        "pay_stub",
        "w2",
        "tax_return",
        "invoice",
        "receipt",
        "form_1099",
        "form_w9",
    ]

    def __init__(self) -> None:
        """Initialize document classifier agent."""
        super().__init__(
            agent_id="document_classifier",
            agent_name="Document Classifier",
        )
        self.openai_client = get_azure_openai_client()

    async def execute(self, input_data: ClassificationInput) -> ClassificationOutput:
        """
        Execute document classification.

        Args:
            input_data: Classification input

        Returns:
            Classification output
        """
        try:
            # Use Azure OpenAI for classification
            document_type, confidence = await self.openai_client.classify_document(
                document_text=input_data.document_text,
                document_types=self.DOCUMENT_TYPES,
            )

            return ClassificationOutput(
                request_id=input_data.request_id,
                document_id=input_data.document_id,
                document_type=document_type,  # type: ignore
                confidence=confidence,
                success=True,
            )

        except Exception as e:
            logger.error(f"Classification failed: {e}")
            return ClassificationOutput(
                request_id=input_data.request_id,
                document_id=input_data.document_id,
                document_type="unknown",
                confidence=0.0,
                success=False,
                error_message=str(e),
            )
