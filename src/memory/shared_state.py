"""In-memory shared state manager for short-term agent coordination."""

from __future__ import annotations

from typing import Any

import structlog

logger = structlog.get_logger()


class SharedStateManager:
    """Manages short-term shared state between agents using an in-memory dictionary."""

    def __init__(self) -> None:
        self._store: dict[str, Any] = {}

    def get(self, key: str) -> Any:
        """Retrieve a value by key.

        Args:
            key: The key to look up.

        Returns:
            The stored value, or None if not found.
        """
        return self._store.get(key)

    def set(self, key: str, value: Any) -> None:
        """Store a value by key.

        Args:
            key: The key to store under.
            value: The value to store.
        """
        self._store[key] = value
        logger.debug("shared_state_set", key=key)

    def get_all(self) -> dict[str, Any]:
        """Return a copy of the entire shared state.

        Returns:
            Dictionary of all stored key-value pairs.
        """
        return dict(self._store)
