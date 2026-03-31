"""Azure OpenAI client wrapper."""

import json
import logging
from typing import Any

from openai import AzureOpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

from src.config.settings import get_settings

logger = logging.getLogger(__name__)


class AzureOpenAIClient:
    """Wrapper for Azure OpenAI client."""

    def __init__(self) -> None:
        """Initialize Azure OpenAI client."""
        self.settings = get_settings()
        self._client: AzureOpenAI | None = None

    def _get_client(self) -> AzureOpenAI:
        """
        Get or create Azure OpenAI client.

        Returns:
            AzureOpenAI instance
        """
        if self._client is None:
            if self.settings.azure_openai_use_managed_identity:
                credential = DefaultAzureCredential()
                token_provider = get_bearer_token_provider(
                    credential, "https://cognitiveservices.azure.com/.default"
                )
                self._client = AzureOpenAI(
                    azure_endpoint=self.settings.azure_openai_endpoint,
                    azure_ad_token_provider=token_provider,
                    api_version=self.settings.azure_openai_api_version,
                )
            else:
                self._client = AzureOpenAI(
                    azure_endpoint=self.settings.azure_openai_endpoint,
                    api_key=self.settings.azure_openai_key,
                    api_version=self.settings.azure_openai_api_version,
                )
            logger.info("Azure OpenAI client initialized")

        return self._client

    async def chat_completion(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.0,
        max_tokens: int | None = None,
        response_format: dict[str, str] | None = None,
    ) -> str:
        """
        Generate chat completion.

        Args:
            messages: List of messages
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            response_format: Response format (e.g., {"type": "json_object"})

        Returns:
            Generated response
        """
        client = self._get_client()

        kwargs: dict[str, Any] = {
            "model": self.settings.azure_openai_deployment,
            "messages": messages,
            "temperature": temperature,
        }

        if max_tokens:
            kwargs["max_tokens"] = max_tokens

        if response_format:
            kwargs["response_format"] = response_format

        response = client.chat.completions.create(**kwargs)

        return response.choices[0].message.content or ""

    async def structured_extraction(
        self,
        prompt: str,
        document_text: str,
        output_schema: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Extract structured data from document.

        Args:
            prompt: Extraction prompt
            document_text: Document text
            output_schema: Expected output schema

        Returns:
            Extracted structured data
        """
        messages = [
            {
                "role": "system",
                "content": "You are a data extraction assistant. Extract information from documents according to the provided schema. Return valid JSON only.",
            },
            {
                "role": "user",
                "content": f"{prompt}\n\nDocument:\n{document_text}\n\nExpected schema:\n{json.dumps(output_schema, indent=2)}",
            },
        ]

        response = await self.chat_completion(
            messages=messages,
            temperature=0.0,
            response_format={"type": "json_object"},
        )

        try:
            return json.loads(response)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            return {}

    async def classify_document(
        self,
        document_text: str,
        document_types: list[str],
    ) -> tuple[str, float]:
        """
        Classify document type.

        Args:
            document_text: Document text
            document_types: List of possible document types

        Returns:
            Tuple of (document_type, confidence)
        """
        types_str = ", ".join(document_types)

        messages = [
            {
                "role": "system",
                "content": "You are a document classification assistant. Classify documents into one of the provided types.",
            },
            {
                "role": "user",
                "content": f"Classify this document into one of these types: {types_str}\n\nDocument:\n{document_text[:2000]}\n\nRespond with JSON containing 'document_type' and 'confidence' (0-1).",
            },
        ]

        response = await self.chat_completion(
            messages=messages,
            temperature=0.0,
            response_format={"type": "json_object"},
        )

        try:
            result = json.loads(response)
            return result.get("document_type", "unknown"), result.get("confidence", 0.0)
        except json.JSONDecodeError:
            logger.error("Failed to parse classification response")
            return "unknown", 0.0

    async def validate_extraction(
        self,
        extracted_data: dict[str, Any],
        validation_rules: list[str],
    ) -> dict[str, Any]:
        """
        Validate extracted data using AI.

        Args:
            extracted_data: Extracted data to validate
            validation_rules: List of validation rules

        Returns:
            Validation results
        """
        rules_str = "\n".join(f"- {rule}" for rule in validation_rules)

        messages = [
            {
                "role": "system",
                "content": "You are a data validation assistant. Validate extracted data against business rules.",
            },
            {
                "role": "user",
                "content": f"Validate this data:\n{json.dumps(extracted_data, indent=2)}\n\nRules:\n{rules_str}\n\nRespond with JSON containing 'is_valid', 'errors', and 'warnings'.",
            },
        ]

        response = await self.chat_completion(
            messages=messages,
            temperature=0.0,
            response_format={"type": "json_object"},
        )

        try:
            return json.loads(response)
        except json.JSONDecodeError:
            logger.error("Failed to parse validation response")
            return {"is_valid": False, "errors": ["Failed to validate"], "warnings": []}


# Singleton instance
_openai_client: AzureOpenAIClient | None = None


def get_azure_openai_client() -> AzureOpenAIClient:
    """
    Get singleton Azure OpenAI client instance.

    Returns:
        AzureOpenAIClient instance
    """
    global _openai_client
    if _openai_client is None:
        _openai_client = AzureOpenAIClient()
    return _openai_client
