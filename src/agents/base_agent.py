"""Base agent class for the multi-agent system."""

import logging
from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar
from datetime import datetime

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

InputType = TypeVar("InputType", bound=BaseModel)
OutputType = TypeVar("OutputType", bound=BaseModel)


class AgentInput(BaseModel):
    """Base input for agents."""

    request_id: str = Field(..., description="Unique request identifier")
    tenant_id: str = Field(..., description="Tenant identifier")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class AgentOutput(BaseModel):
    """Base output from agents."""

    request_id: str = Field(..., description="Request identifier")
    success: bool = Field(..., description="Whether operation succeeded")
    result: dict[str, Any] | None = Field(default=None, description="Result data")
    error_message: str | None = Field(default=None, description="Error message if failed")
    execution_time_ms: float = Field(..., description="Execution time in milliseconds")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Completion timestamp")


class BaseAgent(ABC, Generic[InputType, OutputType]):
    """Base class for all agents in the system."""

    def __init__(self, agent_id: str, agent_name: str) -> None:
        """
        Initialize base agent.

        Args:
            agent_id: Unique agent identifier
            agent_name: Human-readable agent name
        """
        self.agent_id = agent_id
        self.agent_name = agent_name
        self.logger = logging.getLogger(f"{__name__}.{agent_name}")

    @abstractmethod
    async def execute(self, input_data: InputType) -> OutputType:
        """
        Execute the agent's main logic.

        Args:
            input_data: Input data for the agent

        Returns:
            Output from the agent
        """
        pass

    async def run(self, input_data: InputType) -> OutputType:
        """
        Run the agent with timing and error handling.

        Args:
            input_data: Input data

        Returns:
            Agent output
        """
        import time

        start_time = time.time()

        try:
            self.logger.info(f"Agent {self.agent_name} starting execution")
            result = await self.execute(input_data)
            execution_time_ms = (time.time() - start_time) * 1000

            self.logger.info(f"Agent {self.agent_name} completed in {execution_time_ms:.2f}ms")
            return result

        except Exception as e:
            execution_time_ms = (time.time() - start_time) * 1000
            self.logger.error(f"Agent {self.agent_name} failed: {e}", exc_info=True)
            raise

    def validate_input(self, input_data: InputType) -> tuple[bool, str | None]:
        """
        Validate input data.

        Args:
            input_data: Input to validate

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Default implementation - can be overridden
        return True, None


class AgentCapability(BaseModel):
    """Capability description for an agent."""

    capability_name: str = Field(..., description="Name of the capability")
    description: str = Field(..., description="Description of what the capability does")
    input_schema: dict[str, Any] | None = Field(default=None, description="JSON schema for input")
    output_schema: dict[str, Any] | None = Field(default=None, description="JSON schema for output")


class AgentMetadata(BaseModel):
    """Metadata about an agent."""

    agent_id: str = Field(..., description="Unique agent identifier")
    agent_name: str = Field(..., description="Human-readable agent name")
    agent_type: str = Field(..., description="Type of agent (classification, extraction, etc.)")
    version: str = Field(default="1.0.0", description="Agent version")
    capabilities: list[AgentCapability] = Field(default_factory=list, description="Agent capabilities")
    tags: list[str] = Field(default_factory=list, description="Tags for categorization")
