"""Agent registry for managing and discovering agents."""

import logging
from typing import Any, Type

from src.agents.base_agent import BaseAgent, AgentMetadata

logger = logging.getLogger(__name__)


class AgentRegistry:
    """Registry for managing agent instances and metadata."""

    def __init__(self) -> None:
        """Initialize agent registry."""
        self._agents: dict[str, BaseAgent[Any, Any]] = {}
        self._metadata: dict[str, AgentMetadata] = {}

    def register(
        self,
        agent: BaseAgent[Any, Any],
        metadata: AgentMetadata | None = None,
    ) -> None:
        """
        Register an agent.

        Args:
            agent: Agent instance
            metadata: Agent metadata
        """
        if agent.agent_id in self._agents:
            logger.warning(f"Agent {agent.agent_id} already registered, overwriting")

        self._agents[agent.agent_id] = agent

        if metadata:
            self._metadata[agent.agent_id] = metadata
        else:
            # Create default metadata
            self._metadata[agent.agent_id] = AgentMetadata(
                agent_id=agent.agent_id,
                agent_name=agent.agent_name,
                agent_type="generic",
            )

        logger.info(f"Registered agent: {agent.agent_id}")

    def unregister(self, agent_id: str) -> None:
        """
        Unregister an agent.

        Args:
            agent_id: Agent identifier
        """
        if agent_id in self._agents:
            del self._agents[agent_id]
            if agent_id in self._metadata:
                del self._metadata[agent_id]
            logger.info(f"Unregistered agent: {agent_id}")

    def get_agent(self, agent_id: str) -> BaseAgent[Any, Any] | None:
        """
        Get an agent by ID.

        Args:
            agent_id: Agent identifier

        Returns:
            Agent instance or None
        """
        return self._agents.get(agent_id)

    def get_metadata(self, agent_id: str) -> AgentMetadata | None:
        """
        Get agent metadata.

        Args:
            agent_id: Agent identifier

        Returns:
            Agent metadata or None
        """
        return self._metadata.get(agent_id)

    def list_agents(self, agent_type: str | None = None, tags: list[str] | None = None) -> list[AgentMetadata]:
        """
        List all registered agents.

        Args:
            agent_type: Filter by agent type
            tags: Filter by tags

        Returns:
            List of agent metadata
        """
        agents = list(self._metadata.values())

        if agent_type:
            agents = [a for a in agents if a.agent_type == agent_type]

        if tags:
            agents = [a for a in agents if any(tag in a.tags for tag in tags)]

        return agents

    def find_agents_by_capability(self, capability_name: str) -> list[AgentMetadata]:
        """
        Find agents with a specific capability.

        Args:
            capability_name: Capability name

        Returns:
            List of agent metadata
        """
        matching_agents = []

        for metadata in self._metadata.values():
            for capability in metadata.capabilities:
                if capability.capability_name == capability_name:
                    matching_agents.append(metadata)
                    break

        return matching_agents


# Singleton registry
_global_registry: AgentRegistry | None = None


def get_agent_registry() -> AgentRegistry:
    """
    Get the global agent registry.

    Returns:
        AgentRegistry instance
    """
    global _global_registry
    if _global_registry is None:
        _global_registry = AgentRegistry()
    return _global_registry
