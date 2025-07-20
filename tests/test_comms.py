"""Tests for the message bus."""

from __future__ import annotations

from src.comms.message_bus import MessageBus


class TestMessageBus:
    """Tests for MessageBus publish/subscribe."""

    def test_publish_and_get_messages(self, message_bus: MessageBus) -> None:
        """Should publish messages and retrieve them."""
        message_bus.publish("channel1", {"type": "test", "data": "hello"})
        messages = message_bus.get_messages("channel1")
        assert len(messages) == 1
        assert messages[0]["data"] == "hello"

    def test_get_messages_empty_channel(self, message_bus: MessageBus) -> None:
        """Should return empty list for channel with no messages."""
        messages = message_bus.get_messages("empty_channel")
        assert messages == []

    def test_subscribe_receives_messages(self, message_bus: MessageBus) -> None:
        """Subscriber callback should receive published messages."""
        received: list[dict] = []
        message_bus.subscribe("events", lambda msg: received.append(msg))
        message_bus.publish("events", {"type": "event", "value": 42})
        assert len(received) == 1
        assert received[0]["value"] == 42

    def test_multiple_subscribers(self, message_bus: MessageBus) -> None:
        """Multiple subscribers should all receive messages."""
        received_a: list[dict] = []
        received_b: list[dict] = []
        message_bus.subscribe("multi", lambda msg: received_a.append(msg))
        message_bus.subscribe("multi", lambda msg: received_b.append(msg))
        message_bus.publish("multi", {"data": "shared"})
        assert len(received_a) == 1
        assert len(received_b) == 1

    def test_multiple_messages(self, message_bus: MessageBus) -> None:
        """Should accumulate multiple messages on a channel."""
        message_bus.publish("log", {"seq": 1})
        message_bus.publish("log", {"seq": 2})
        message_bus.publish("log", {"seq": 3})
        messages = message_bus.get_messages("log")
        assert len(messages) == 3

    def test_channels_are_independent(self, message_bus: MessageBus) -> None:
        """Messages on different channels should be independent."""
        message_bus.publish("ch1", {"from": "ch1"})
        message_bus.publish("ch2", {"from": "ch2"})
        assert len(message_bus.get_messages("ch1")) == 1
        assert len(message_bus.get_messages("ch2")) == 1
        assert message_bus.get_messages("ch1")[0]["from"] == "ch1"
