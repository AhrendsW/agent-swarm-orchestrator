"""Supervisor node for orchestrating worker agents."""

from __future__ import annotations

from typing import Any, Callable

import structlog
from langgraph.types import Send

logger = structlog.get_logger()


def create_supervisor_node(workers: list[str]) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """Create a supervisor node that analyzes tasks and dispatches to workers.

    Args:
        workers: List of available worker names.

    Returns:
        A callable supervisor node function.
    """

    def supervisor_node(state: dict[str, Any]) -> dict[str, Any]:
        """Analyze the current state and decide which workers to dispatch."""
        messages = state.get("messages", [])
        iteration = state.get("iteration", 0)

        logger.info(
            "supervisor_deciding",
            iteration=iteration,
            num_messages=len(messages),
            available_workers=workers,
        )

        tasks: list[dict[str, Any]] = []
        if messages and not state.get("tasks"):
            last_message = messages[-1]
            content = (
                last_message.content
                if hasattr(last_message, "content")
                else str(last_message.get("content", ""))
            )
            for worker in workers:
                tasks.append(
                    {
                        "description": content,
                        "assigned_to": worker,
                    }
                )
        elif state.get("tasks"):
            tasks = state["tasks"]

        return {
            "tasks": tasks,
            "active_agents": workers,
            "iteration": iteration + 1,
            "status": "dispatching",
        }

    return supervisor_node


def route_tasks(state: dict[str, Any]) -> list[Send]:
    """Route tasks to worker nodes using LangGraph Send for dynamic fan-out.

    Args:
        state: Current swarm state containing tasks to dispatch.

    Returns:
        List of Send objects directing tasks to appropriate worker nodes.
    """
    tasks = state.get("tasks", [])
    sends: list[Send] = []

    for task in tasks:
        worker_name = task.get("assigned_to", "")
        if worker_name:
            sends.append(
                Send(
                    worker_name,
                    {
                        "task": task,
                        "messages": state.get("messages", []),
                        "tasks": [task],
                        "results": [],
                        "active_agents": [worker_name],
                        "iteration": state.get("iteration", 0),
                        "status": "processing",
                    },
                )
            )

    logger.info("routing_tasks", num_sends=len(sends))
    return sends
