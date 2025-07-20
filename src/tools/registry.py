"""Tool registry for managing agent tools."""

from __future__ import annotations

from typing import Any

import structlog

logger = structlog.get_logger()


class ToolRegistry:
    """Registry for managing tools available to agents."""

    def __init__(self) -> None:
        self._tools: dict[str, Any] = {}

    def register(self, name: str, tool: Any) -> None:
        """Register a tool by name.

        Args:
            name: Unique tool identifier.
            tool: The tool object or callable.
        """
        self._tools[name] = tool
        logger.info("tool_registered", name=name)

    def get(self, name: str) -> Any:
        """Retrieve a tool by name.

        Args:
            name: Tool identifier.

        Returns:
            The tool object, or None if not found.
        """
        return self._tools.get(name)

    def list_tools(self) -> list[str]:
        """List all registered tool names.

        Returns:
            List of registered tool name strings.
        """
        return list(self._tools.keys())
