"""Tests for agent lifecycle management."""

from __future__ import annotations

from src.core.lifecycle import AgentLifecycle


class TestAgentLifecycleRegister:
    """Tests for register and get_active."""

    def test_register_agent(self, lifecycle: AgentLifecycle) -> None:
        """Registering an agent should make it appear in get_active."""
        lifecycle.register("worker_a")
        assert "worker_a" in lifecycle.get_active()

    def test_register_with_config(self, lifecycle: AgentLifecycle) -> None:
        """Registering with config should store it."""
        lifecycle.register("worker_b", config={"model": "gpt-4o"})
        assert lifecycle._agents["worker_b"]["config"] == {"model": "gpt-4o"}

    def test_register_multiple_agents(self, lifecycle: AgentLifecycle) -> None:
        """Should be able to register multiple agents."""
        lifecycle.register("a")
        lifecycle.register("b")
        lifecycle.register("c")
        active = lifecycle.get_active()
        assert len(active) == 3
        assert set(active) == {"a", "b", "c"}

    def test_get_active_empty(self, lifecycle: AgentLifecycle) -> None:
        """get_active should return empty list when no agents registered."""
        assert lifecycle.get_active() == []


class TestAgentLifecycleDeregister:
    """Tests for deregister."""

    def test_deregister_removes_agent(self, lifecycle: AgentLifecycle) -> None:
        """Deregistering should remove the agent from active list."""
        lifecycle.register("worker_a")
        lifecycle.deregister("worker_a")
        assert "worker_a" not in lifecycle.get_active()
        assert lifecycle.get_active() == []

    def test_deregister_unknown_agent(self, lifecycle: AgentLifecycle) -> None:
        """Deregistering an unknown agent should not raise."""
        lifecycle.deregister("nonexistent")  # should not raise

    def test_deregister_leaves_others(self, lifecycle: AgentLifecycle) -> None:
        """Deregistering one agent should not affect others."""
        lifecycle.register("a")
        lifecycle.register("b")
        lifecycle.deregister("a")
        assert lifecycle.get_active() == ["b"]


class TestAgentLifecycleHealthCheck:
    """Tests for health_check."""

    def test_health_check_active_agent(self, lifecycle: AgentLifecycle) -> None:
        """Health check for an active agent should return True."""
        lifecycle.register("worker_a")
        assert lifecycle.health_check("worker_a") is True

    def test_health_check_unregistered_agent(self, lifecycle: AgentLifecycle) -> None:
        """Health check for an unregistered agent should return False."""
        assert lifecycle.health_check("nonexistent") is False

    def test_health_check_after_deregister(self, lifecycle: AgentLifecycle) -> None:
        """Health check after deregister should return False."""
        lifecycle.register("worker_a")
        lifecycle.deregister("worker_a")
        assert lifecycle.health_check("worker_a") is False
