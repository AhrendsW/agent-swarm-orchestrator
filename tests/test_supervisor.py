"""Tests for supervisor node and routing."""

from __future__ import annotations

from src.core.supervisor import create_supervisor_node, route_tasks


class TestCreateSupervisorNode:
    """Tests for supervisor node creation."""

    def test_create_supervisor_node_returns_callable(self) -> None:
        """Supervisor node factory should return a callable."""
        node = create_supervisor_node(["worker_a", "worker_b"])
        assert callable(node)

    def test_supervisor_node_sets_iteration(self) -> None:
        """Supervisor node should increment the iteration count."""
        node = create_supervisor_node(["worker_a"])
        state = {
            "messages": [{"role": "user", "content": "Do something"}],
            "tasks": [],
            "results": [],
            "active_agents": [],
            "iteration": 0,
            "status": "idle",
        }
        result = node(state)
        assert result["iteration"] == 1

    def test_supervisor_node_creates_tasks_from_messages(self) -> None:
        """Supervisor should create tasks from messages when no tasks exist."""
        workers = ["worker_a", "worker_b"]
        node = create_supervisor_node(workers)
        state = {
            "messages": [{"role": "user", "content": "Analyze this data"}],
            "tasks": [],
            "results": [],
            "active_agents": [],
            "iteration": 0,
            "status": "idle",
        }
        result = node(state)
        assert len(result["tasks"]) == len(workers)
        assert result["active_agents"] == workers

    def test_supervisor_node_keeps_existing_tasks(self) -> None:
        """Supervisor should keep existing tasks if already present."""
        node = create_supervisor_node(["worker_a"])
        existing_tasks = [{"description": "existing task", "assigned_to": "worker_a"}]
        state = {
            "messages": [{"role": "user", "content": "hello"}],
            "tasks": existing_tasks,
            "results": [],
            "active_agents": [],
            "iteration": 0,
            "status": "idle",
        }
        result = node(state)
        assert result["tasks"] == existing_tasks


class TestRouteTasks:
    """Tests for the route_tasks function."""

    def test_route_tasks_returns_send_objects(self) -> None:
        """route_tasks should return Send objects for each task."""
        state = {
            "messages": [],
            "tasks": [
                {"description": "task 1", "assigned_to": "worker_a"},
                {"description": "task 2", "assigned_to": "worker_b"},
            ],
            "results": [],
            "active_agents": ["worker_a", "worker_b"],
            "iteration": 1,
            "status": "dispatching",
        }
        sends = route_tasks(state)
        assert len(sends) == 2

    def test_route_tasks_empty_tasks(self) -> None:
        """route_tasks should return empty list when no tasks."""
        state = {
            "messages": [],
            "tasks": [],
            "results": [],
            "active_agents": [],
            "iteration": 0,
            "status": "idle",
        }
        sends = route_tasks(state)
        assert sends == []

    def test_route_tasks_skips_unassigned(self) -> None:
        """route_tasks should skip tasks without assigned_to."""
        state = {
            "messages": [],
            "tasks": [{"description": "no worker"}],
            "results": [],
            "active_agents": [],
            "iteration": 0,
            "status": "idle",
        }
        sends = route_tasks(state)
        assert sends == []
