"""Tests for dynamic fan-out and aggregation utilities."""

from __future__ import annotations

from langgraph.types import Send

from src.swarm.dynamic import aggregate_results, fan_out


class TestFanOut:
    """Tests for the fan_out function."""

    def test_fan_out_returns_send_objects(self) -> None:
        """fan_out should return Send objects for tasks assigned to known workers."""
        state = {
            "tasks": [
                {"description": "task 1", "assigned_to": "worker_a"},
                {"description": "task 2", "assigned_to": "worker_b"},
            ],
            "messages": [],
            "iteration": 0,
        }
        workers = ["worker_a", "worker_b"]
        sends = fan_out(state, workers)
        assert len(sends) == 2
        assert all(isinstance(s, Send) for s in sends)

    def test_fan_out_filters_unknown_workers(self) -> None:
        """fan_out should skip tasks assigned to workers not in the list."""
        state = {
            "tasks": [
                {"description": "task 1", "assigned_to": "worker_a"},
                {"description": "task 2", "assigned_to": "worker_c"},
            ],
            "messages": [],
            "iteration": 0,
        }
        workers = ["worker_a", "worker_b"]
        sends = fan_out(state, workers)
        assert len(sends) == 1

    def test_fan_out_empty_tasks(self) -> None:
        """fan_out should return an empty list when there are no tasks."""
        state = {"tasks": [], "messages": [], "iteration": 0}
        sends = fan_out(state, ["worker_a"])
        assert sends == []

    def test_fan_out_no_tasks_key(self) -> None:
        """fan_out should handle missing tasks key gracefully."""
        state = {"messages": [], "iteration": 0}
        sends = fan_out(state, ["worker_a"])
        assert sends == []

    def test_fan_out_send_target_matches_worker(self) -> None:
        """Each Send's node should match the assigned worker name."""
        state = {
            "tasks": [{"description": "do work", "assigned_to": "analyst"}],
            "messages": [{"role": "user", "content": "hello"}],
            "iteration": 2,
        }
        sends = fan_out(state, ["analyst"])
        assert len(sends) == 1
        assert sends[0].node == "analyst"

    def test_fan_out_preserves_messages_in_send(self) -> None:
        """Send args should include the current messages from state."""
        messages = [{"role": "user", "content": "analyze this"}]
        state = {
            "tasks": [{"description": "task", "assigned_to": "w1"}],
            "messages": messages,
            "iteration": 1,
        }
        sends = fan_out(state, ["w1"])
        assert sends[0].arg["messages"] == messages


class TestAggregateResults:
    """Tests for the aggregate_results function."""

    def test_aggregate_all_completed(self) -> None:
        """aggregate_results should set status to 'completed' when all succeed."""
        state = {
            "results": [
                {"agent": "w1", "status": "completed", "output": "done"},
                {"agent": "w2", "status": "completed", "output": "done"},
            ],
        }
        result = aggregate_results(state)
        assert result["status"] == "completed"

    def test_aggregate_with_failures(self) -> None:
        """aggregate_results should set status to 'partial' on mixed results."""
        state = {
            "results": [
                {"agent": "w1", "status": "completed", "output": "ok"},
                {"agent": "w2", "status": "failed", "output": "error"},
            ],
        }
        result = aggregate_results(state)
        assert result["status"] == "partial"

    def test_aggregate_all_failed(self) -> None:
        """aggregate_results should set status to 'failed' when all fail."""
        state = {
            "results": [
                {"agent": "w1", "status": "failed", "output": "error"},
                {"agent": "w2", "status": "failed", "output": "error"},
            ],
        }
        result = aggregate_results(state)
        assert result["status"] == "failed"

    def test_aggregate_empty_results(self) -> None:
        """aggregate_results should handle empty results."""
        state = {"results": []}
        result = aggregate_results(state)
        assert result["status"] == "completed"
        assert result["results"] == []

    def test_aggregate_no_results_key(self) -> None:
        """aggregate_results should handle missing results key."""
        state = {}
        result = aggregate_results(state)
        assert result["results"] == []

    def test_aggregate_produces_summary_message(self) -> None:
        """aggregate_results should include a summary message."""
        state = {
            "results": [
                {"agent": "w1", "status": "completed", "output": "ok"},
            ],
        }
        result = aggregate_results(state)
        assert len(result["messages"]) == 1
        assert "1 completed" in result["messages"][0]["content"]
        assert "0 failed" in result["messages"][0]["content"]
