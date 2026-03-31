"""Azure Document Intelligence client wrapper."""

import logging
from typing import Any

from azure.ai.formrecognizer import DocumentAnalysisClient
from azure.core.credentials import AzureKeyCredential
from azure.identity import DefaultAzureCredential

from src.config.settings import get_settings

logger = logging.getLogger(__name__)


class DocumentIntelligenceClient:
    """Wrapper for Azure Document Intelligence client."""

    def __init__(self) -> None:
        """Initialize Document Intelligence client."""
        self.settings = get_settings()
        self._client: DocumentAnalysisClient | None = None

    def _get_client(self) -> DocumentAnalysisClient:
        """
        Get or create Document Intelligence client.

        Returns:
            DocumentAnalysisClient instance
        """
        if self._client is None:
            if self.settings.document_intelligence_use_managed_identity:
                credential = DefaultAzureCredential()
            else:
                credential = AzureKeyCredential(self.settings.document_intelligence_key)

            self._client = DocumentAnalysisClient(
                endpoint=self.settings.document_intelligence_endpoint,
                credential=credential,
            )
            logger.info("Document Intelligence client initialized")

        return self._client

    async def analyze_document(
        self,
        document_data: bytes,
        model_id: str = "prebuilt-document",
    ) -> dict[str, Any]:
        """
        Analyze document using Document Intelligence.

        Args:
            document_data: Document data
            model_id: Model ID to use

        Returns:
            Analysis result dictionary
        """
        client = self._get_client()

        poller = client.begin_analyze_document(model_id=model_id, document=document_data)
        result = poller.result()

        # Convert result to dictionary
        return self._convert_result_to_dict(result)

    async def analyze_invoice(self, document_data: bytes) -> dict[str, Any]:
        """
        Analyze invoice document.

        Args:
            document_data: Document data

        Returns:
            Analysis result
        """
        return await self.analyze_document(document_data, model_id="prebuilt-invoice")

    async def analyze_receipt(self, document_data: bytes) -> dict[str, Any]:
        """
        Analyze receipt document.

        Args:
            document_data: Document data

        Returns:
            Analysis result
        """
        return await self.analyze_document(document_data, model_id="prebuilt-receipt")

    async def analyze_id_document(self, document_data: bytes) -> dict[str, Any]:
        """
        Analyze ID document (passport, driver's license, etc.).

        Args:
            document_data: Document data

        Returns:
            Analysis result
        """
        return await self.analyze_document(document_data, model_id="prebuilt-idDocument")

    async def analyze_tax_form(self, document_data: bytes) -> dict[str, Any]:
        """
        Analyze tax form (W-2, 1099, etc.).

        Args:
            document_data: Document data

        Returns:
            Analysis result
        """
        return await self.analyze_document(document_data, model_id="prebuilt-tax.us")

    def _convert_result_to_dict(self, result: Any) -> dict[str, Any]:
        """
        Convert analysis result to dictionary.

        Args:
            result: Analysis result from SDK

        Returns:
            Dictionary representation
        """
        output: dict[str, Any] = {
            "pages": [],
            "tables": [],
            "key_value_pairs": [],
            "fields": {},
        }

        # Extract pages
        for page in result.pages:
            page_dict = {
                "page_number": page.page_number,
                "width": page.width,
                "height": page.height,
                "unit": page.unit,
                "lines": [
                    {
                        "content": line.content,
                        "bounding_box": line.polygon if hasattr(line, "polygon") else None,
                    }
                    for line in (page.lines or [])
                ],
            }
            output["pages"].append(page_dict)

        # Extract tables
        for table in result.tables or []:
            table_dict = {
                "row_count": table.row_count,
                "column_count": table.column_count,
                "cells": [
                    {
                        "row_index": cell.row_index,
                        "column_index": cell.column_index,
                        "content": cell.content,
                    }
                    for cell in table.cells
                ],
            }
            output["tables"].append(table_dict)

        # Extract key-value pairs
        for kv_pair in result.key_value_pairs or []:
            if kv_pair.key and kv_pair.value:
                output["key_value_pairs"].append(
                    {
                        "key": kv_pair.key.content,
                        "value": kv_pair.value.content,
                        "confidence": kv_pair.confidence,
                    }
                )

        # Extract document fields (for prebuilt models)
        if hasattr(result, "documents") and result.documents:
            for doc in result.documents:
                if hasattr(doc, "fields"):
                    for field_name, field in doc.fields.items():
                        output["fields"][field_name] = {
                            "value": field.value if hasattr(field, "value") else field.content,
                            "confidence": field.confidence if hasattr(field, "confidence") else None,
                        }

        return output


# Singleton instance
_doc_intelligence_client: DocumentIntelligenceClient | None = None


def get_document_intelligence_client() -> DocumentIntelligenceClient:
    """
    Get singleton Document Intelligence client instance.

    Returns:
        DocumentIntelligenceClient instance
    """
    global _doc_intelligence_client
    if _doc_intelligence_client is None:
        _doc_intelligence_client = DocumentIntelligenceClient()
    return _doc_intelligence_client
