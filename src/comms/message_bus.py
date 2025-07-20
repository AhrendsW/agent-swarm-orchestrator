"""In-memory message bus for inter-agent communication."""

from __future__ import annotations

from typing import Any, Callable

import structlog

logger = structlog.get_logger()


class MessageBus:
    """Simple in-memory pub/sub message bus for agent communication."""

    def __init__(self) -> None:
        self._channels: dict[str, list[dict[str, Any]]] = {}
        self._subscribers: dict[str, list[Callable[[dict[str, Any]], None]]] = {}

    def publish(self, channel: str, message: dict[str, Any]) -> None:
        """Publish a message to a channel.

        Args:
            channel: The channel name to publish to.
            message: The message dictionary to publish.
        """
        if channel not in self._channels:
            self._channels[channel] = []
        self._channels[channel].append(message)

        # Notify subscribers
        for callback in self._subscribers.get(channel, []):
            callback(message)

        logger.debug("message_published", channel=channel)

    def subscribe(self, channel: str, callback: Callable[[dict[str, Any]], None]) -> None:
        """Subscribe to a channel with a callback.

        Args:
            channel: The channel name to subscribe to.
            callback: Function to call when a message is published.
        """
        if channel not in self._subscribers:
            self._subscribers[channel] = []
        self._subscribers[channel].append(callback)
        logger.debug("subscriber_added", channel=channel)

    def get_messages(self, channel: str) -> list[dict[str, Any]]:
        """Get all messages from a channel.

        Args:
            channel: The channel name to retrieve messages from.

        Returns:
            List of message dictionaries for the channel.
        """
        return list(self._channels.get(channel, []))
