"""Agent lifecycle management."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import structlog

logger = structlog.get_logger()


@dataclass
class AgentLifecycle:
    """Manages the lifecycle of agents in the swarm."""

    _agents: dict[str, dict[str, Any]] = field(default_factory=dict)

    def register(self, name: str, config: dict[str, Any] | None = None) -> None:
        """Register a new agent with the given configuration.

        Args:
            name: Unique agent identifier.
            config: Optional configuration dictionary for the agent.
        """
        self._agents[name] = {
            "config": config or {},
            "status": "active",
        }
        logger.info("agent_registered", agent=name)

    def deregister(self, name: str) -> None:
        """Remove an agent from the swarm.

        Args:
            name: Agent identifier to remove.
        """
        if name in self._agents:
            del self._agents[name]
            logger.info("agent_deregistered", agent=name)

    def get_active(self) -> list[str]:
        """Return list of active agent names.

        Returns:
            List of names of currently active agents.
        """
        return [name for name, info in self._agents.items() if info.get("status") == "active"]

    def health_check(self, name: str) -> bool:
        """Check if an agent is healthy and active.

        Args:
            name: Agent identifier to check.

        Returns:
            True if the agent is registered and active, False otherwise.
        """
        agent = self._agents.get(name)
        if agent is None:
            return False
        return agent.get("status") == "active"
