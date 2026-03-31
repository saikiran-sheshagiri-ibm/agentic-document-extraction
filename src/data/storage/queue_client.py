"""Azure Storage Queue client for message processing."""

import json
import logging
from typing import Any

from azure.identity import DefaultAzureCredential
from azure.storage.queue import QueueServiceClient, QueueClient, QueueMessage

from src.config.settings import get_settings

logger = logging.getLogger(__name__)


class QueueStorageClient:
    """Client for Azure Storage Queue operations."""

    def __init__(self) -> None:
        """Initialize queue storage client."""
        self.settings = get_settings()
        self._service_client: QueueServiceClient | None = None

    def _get_service_client(self) -> QueueServiceClient:
        """
        Get or create queue service client.

        Returns:
            QueueServiceClient instance
        """
        if self._service_client is None:
            if self.settings.storage_connection_string:
                self._service_client = QueueServiceClient.from_connection_string(
                    self.settings.storage_connection_string
                )
            else:
                # Use managed identity
                credential = DefaultAzureCredential()
                account_url = f"https://{self.settings.storage_account_name}.queue.core.windows.net"
                self._service_client = QueueServiceClient(account_url=account_url, credential=credential)

            logger.info("Queue storage client initialized")

        return self._service_client

    def get_queue_client(self, queue_name: str) -> QueueClient:
        """
        Get queue client.

        Args:
            queue_name: Name of the queue

        Returns:
            QueueClient instance
        """
        service_client = self._get_service_client()
        return service_client.get_queue_client(queue_name)

    async def send_message(
        self,
        queue_name: str,
        message: dict[str, Any] | str,
        visibility_timeout: int | None = None,
        time_to_live: int | None = None,
    ) -> QueueMessage:
        """
        Send a message to a queue.

        Args:
            queue_name: Queue name
            message: Message content (dict will be JSON serialized)
            visibility_timeout: Message visibility timeout in seconds
            time_to_live: Message time-to-live in seconds

        Returns:
            QueueMessage with message metadata
        """
        queue_client = self.get_queue_client(queue_name)

        # Serialize dict to JSON
        if isinstance(message, dict):
            message_text = json.dumps(message)
        else:
            message_text = message

        result = queue_client.send_message(
            content=message_text,
            visibility_timeout=visibility_timeout,
            time_to_live=time_to_live,
        )

        logger.info(f"Sent message to queue: {queue_name}")
        return result

    async def receive_messages(
        self,
        queue_name: str,
        max_messages: int = 1,
        visibility_timeout: int | None = None,
    ) -> list[QueueMessage]:
        """
        Receive messages from a queue.

        Args:
            queue_name: Queue name
            max_messages: Maximum number of messages to receive
            visibility_timeout: Visibility timeout in seconds

        Returns:
            List of queue messages
        """
        queue_client = self.get_queue_client(queue_name)

        messages = queue_client.receive_messages(
            messages_per_page=max_messages,
            visibility_timeout=visibility_timeout,
        )

        message_list = list(messages)
        logger.info(f"Received {len(message_list)} messages from queue: {queue_name}")
        return message_list

    async def delete_message(self, queue_name: str, message: QueueMessage) -> None:
        """
        Delete a message from the queue.

        Args:
            queue_name: Queue name
            message: Message to delete
        """
        queue_client = self.get_queue_client(queue_name)
        queue_client.delete_message(message.id, message.pop_receipt)

        logger.info(f"Deleted message from queue: {queue_name}")

    async def peek_messages(self, queue_name: str, max_messages: int = 1) -> list[QueueMessage]:
        """
        Peek messages without removing them from the queue.

        Args:
            queue_name: Queue name
            max_messages: Maximum number of messages to peek

        Returns:
            List of queue messages
        """
        queue_client = self.get_queue_client(queue_name)
        messages = queue_client.peek_messages(max_messages=max_messages)

        message_list = list(messages)
        logger.info(f"Peeked {len(message_list)} messages from queue: {queue_name}")
        return message_list

    async def get_queue_length(self, queue_name: str) -> int:
        """
        Get approximate queue length.

        Args:
            queue_name: Queue name

        Returns:
            Approximate number of messages in queue
        """
        queue_client = self.get_queue_client(queue_name)
        properties = queue_client.get_queue_properties()

        return properties.approximate_message_count

    async def clear_queue(self, queue_name: str) -> None:
        """
        Clear all messages from a queue.

        Args:
            queue_name: Queue name
        """
        queue_client = self.get_queue_client(queue_name)
        queue_client.clear_messages()

        logger.info(f"Cleared all messages from queue: {queue_name}")

    def parse_message(self, message: QueueMessage) -> dict[str, Any]:
        """
        Parse JSON message content.

        Args:
            message: Queue message

        Returns:
            Parsed message content
        """
        try:
            return json.loads(message.content)
        except json.JSONDecodeError:
            logger.warning(f"Failed to parse message as JSON: {message.content}")
            return {"raw_content": message.content}


# Singleton instance
_queue_client: QueueStorageClient | None = None


def get_queue_storage_client() -> QueueStorageClient:
    """
    Get singleton queue storage client instance.

    Returns:
        QueueStorageClient instance
    """
    global _queue_client
    if _queue_client is None:
        _queue_client = QueueStorageClient()
    return _queue_client
