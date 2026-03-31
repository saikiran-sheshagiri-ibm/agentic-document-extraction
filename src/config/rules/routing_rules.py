"""Routing rules for document workflow selection."""

from typing import Literal

from pydantic import BaseModel, Field


DocumentType = Literal[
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
    "unknown",
]

WorkflowType = Literal["kyc", "loan_processing", "invoice_processing", "tax_analysis", "generic"]


class RoutingRule(BaseModel):
    """Rule for routing documents to appropriate workflow."""

    document_type: DocumentType
    workflow: WorkflowType
    priority: int = Field(default=5, ge=1, le=10, description="Processing priority (1=highest)")
    requires_human_review: bool = Field(default=False, description="Whether human review is required")
    confidence_threshold: float = Field(default=0.85, ge=0.0, le=1.0, description="Confidence threshold")


class DocumentRouter:
    """Router for directing documents to appropriate processing workflows."""

    def __init__(self) -> None:
        """Initialize document router with default rules."""
        self.rules: dict[DocumentType, RoutingRule] = {}
        self._init_default_rules()

    def _init_default_rules(self) -> None:
        """Initialize default routing rules."""
        # KYC documents
        self.rules["passport"] = RoutingRule(
            document_type="passport",
            workflow="kyc",
            priority=1,
            requires_human_review=False,
            confidence_threshold=0.90,
        )
        self.rules["drivers_license"] = RoutingRule(
            document_type="drivers_license",
            workflow="kyc",
            priority=1,
            requires_human_review=False,
            confidence_threshold=0.90,
        )
        self.rules["national_id"] = RoutingRule(
            document_type="national_id",
            workflow="kyc",
            priority=1,
            requires_human_review=False,
            confidence_threshold=0.90,
        )
        self.rules["bank_statement"] = RoutingRule(
            document_type="bank_statement",
            workflow="kyc",
            priority=2,
            requires_human_review=False,
            confidence_threshold=0.85,
        )
        self.rules["utility_bill"] = RoutingRule(
            document_type="utility_bill",
            workflow="kyc",
            priority=3,
            requires_human_review=False,
            confidence_threshold=0.85,
        )

        # Loan processing documents
        self.rules["pay_stub"] = RoutingRule(
            document_type="pay_stub",
            workflow="loan_processing",
            priority=2,
            requires_human_review=False,
            confidence_threshold=0.85,
        )
        self.rules["w2"] = RoutingRule(
            document_type="w2",
            workflow="loan_processing",
            priority=2,
            requires_human_review=False,
            confidence_threshold=0.90,
        )
        self.rules["tax_return"] = RoutingRule(
            document_type="tax_return",
            workflow="loan_processing",
            priority=2,
            requires_human_review=True,
            confidence_threshold=0.90,
        )

        # Invoice processing documents
        self.rules["invoice"] = RoutingRule(
            document_type="invoice",
            workflow="invoice_processing",
            priority=3,
            requires_human_review=False,
            confidence_threshold=0.85,
        )
        self.rules["receipt"] = RoutingRule(
            document_type="receipt",
            workflow="invoice_processing",
            priority=4,
            requires_human_review=False,
            confidence_threshold=0.80,
        )

        # Tax documents
        self.rules["form_1099"] = RoutingRule(
            document_type="form_1099",
            workflow="tax_analysis",
            priority=2,
            requires_human_review=False,
            confidence_threshold=0.90,
        )
        self.rules["form_w9"] = RoutingRule(
            document_type="form_w9",
            workflow="tax_analysis",
            priority=3,
            requires_human_review=False,
            confidence_threshold=0.85,
        )

        # Unknown documents
        self.rules["unknown"] = RoutingRule(
            document_type="unknown",
            workflow="generic",
            priority=10,
            requires_human_review=True,
            confidence_threshold=0.70,
        )

    def get_workflow(self, document_type: DocumentType) -> WorkflowType:
        """
        Get workflow for a document type.

        Args:
            document_type: Type of document

        Returns:
            Workflow to use for processing
        """
        rule = self.rules.get(document_type, self.rules["unknown"])
        return rule.workflow

    def get_routing_rule(self, document_type: DocumentType) -> RoutingRule:
        """
        Get complete routing rule for a document type.

        Args:
            document_type: Type of document

        Returns:
            Routing rule
        """
        return self.rules.get(document_type, self.rules["unknown"])

    def requires_review(self, document_type: DocumentType, confidence: float) -> bool:
        """
        Determine if document requires human review.

        Args:
            document_type: Type of document
            confidence: Classification confidence

        Returns:
            True if review required
        """
        rule = self.rules.get(document_type, self.rules["unknown"])

        # Require review if confidence is below threshold or rule mandates it
        return rule.requires_human_review or confidence < rule.confidence_threshold

    def get_priority(self, document_type: DocumentType) -> int:
        """
        Get processing priority for document type.

        Args:
            document_type: Type of document

        Returns:
            Priority (1=highest, 10=lowest)
        """
        rule = self.rules.get(document_type, self.rules["unknown"])
        return rule.priority
