"""Factory for creating worker agent nodes."""

from __future__ import annotations

from typing import Any, Callable

import structlog

logger = structlog.get_logger()


def create_worker_node(
    name: str,
    tools: list[Any] | None = None,
    system_prompt: str = "You are a helpful assistant.",
) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """Create a worker node function for use in a LangGraph swarm.

    Args:
        name: The worker name identifier.
        tools: Optional list of tools the worker can use.
        system_prompt: The system prompt for this worker.

    Returns:
        A callable node function that processes state and returns updated state.
    """
    _tools = tools or []

    def worker_node(state: dict[str, Any]) -> dict[str, Any]:
        """Process the assigned task and return results."""
        logger.info("worker_executing", worker=name, task_count=len(state.get("tasks", [])))

        task = state.get("task", {})
        task_description = task.get("description", "") if isinstance(task, dict) else str(task)

        result = {
            "agent": name,
            "task": task_description,
            "output": f"Worker '{name}' processed: {task_description}",
            "tools_available": [str(t) for t in _tools],
            "status": "completed",
        }

        return {
            "results": [result],
            "messages": [
                {
                    "role": "assistant",
                    "content": f"[{name}] Completed task: {task_description}",
                }
            ],
        }

    worker_node.__name__ = name
    worker_node.__qualname__ = name
    return worker_node
