"""Shared test fixtures for agent-swarm-orchestrator tests."""

from __future__ import annotations

import pytest

from src.comms.message_bus import MessageBus
from src.core.lifecycle import AgentLifecycle
from src.memory.shared_state import SharedStateManager
from src.metrics.tracker import PerformanceTracker
from src.tools.registry import ToolRegistry


@pytest.fixture
def shared_state() -> SharedStateManager:
    """Provide a fresh SharedStateManager instance."""
    return SharedStateManager()


@pytest.fixture
def message_bus() -> MessageBus:
    """Provide a fresh MessageBus instance."""
    return MessageBus()


@pytest.fixture
def lifecycle() -> AgentLifecycle:
    """Provide a fresh AgentLifecycle instance."""
    return AgentLifecycle()


@pytest.fixture
def tool_registry() -> ToolRegistry:
    """Provide a fresh ToolRegistry instance."""
    return ToolRegistry()


@pytest.fixture
def tracker() -> PerformanceTracker:
    """Provide a fresh PerformanceTracker instance."""
    return PerformanceTracker()
