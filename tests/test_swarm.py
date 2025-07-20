"""Tests for swarm graph building and state."""

from __future__ import annotations

from src.swarm.graph import build_swarm_graph


class TestSwarmState:
    """Tests for SwarmState structure."""

    def test_swarm_state_has_required_keys(self) -> None:
        """SwarmState should define the expected annotation keys."""
        from src.swarm.state import SwarmState

        annotations = SwarmState.__annotations__
        assert "messages" in annotations
        assert "tasks" in annotations
        assert "results" in annotations
        assert "active_agents" in annotations
        assert "iteration" in annotations
        assert "status" in annotations


class TestBuildSwarmGraph:
    """Tests for the swarm graph builder."""

    def test_build_swarm_graph_returns_compiled_graph(self) -> None:
        """build_swarm_graph should return a compiled graph object."""
        workers = {
            "worker_a": {"system_prompt": "You are worker A."},
            "worker_b": {"system_prompt": "You are worker B."},
        }
        graph = build_swarm_graph(workers=workers)
        assert graph is not None

    def test_build_swarm_graph_default_workers(self) -> None:
        """build_swarm_graph should work with default workers."""
        graph = build_swarm_graph()
        assert graph is not None

    def test_build_swarm_graph_single_worker(self) -> None:
        """build_swarm_graph should work with a single worker."""
        workers = {"solo": {"system_prompt": "Solo worker."}}
        graph = build_swarm_graph(workers=workers)
        assert graph is not None
