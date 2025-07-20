"""Dynamic fan-out and aggregation utilities."""

from __future__ import annotations

from typing import Any

import structlog
from langgraph.types import Send

logger = structlog.get_logger()


def fan_out(state: dict[str, Any], workers: list[str]) -> list[Send]:
    """Create Send objects for dynamic fan-out to worker nodes.

    Args:
        state: Current swarm state.
        workers: List of worker node names to fan out to.

    Returns:
        List of Send objects for parallel execution.
    """
    tasks = state.get("tasks", [])
    sends: list[Send] = []

    for task in tasks:
        assigned = task.get("assigned_to", "")
        if assigned in workers:
            sends.append(
                Send(
                    assigned,
                    {
                        "task": task,
                        "messages": state.get("messages", []),
                        "tasks": [task],
                        "results": [],
                        "active_agents": [assigned],
                        "iteration": state.get("iteration", 0),
                        "status": "processing",
                    },
                )
            )

    logger.info("fan_out", num_tasks=len(tasks), num_sends=len(sends))
    return sends


def aggregate_results(state: dict[str, Any]) -> dict[str, Any]:
    """Aggregate results from worker nodes.

    Args:
        state: Current swarm state with worker results.

    Returns:
        Updated state with aggregated results and status.
    """
    results = state.get("results", [])
    completed = [r for r in results if r.get("status") == "completed"]
    failed = [r for r in results if r.get("status") == "failed"]

    logger.info(
        "aggregating_results",
        total=len(results),
        completed=len(completed),
        failed=len(failed),
    )

    status = "completed" if not failed else "partial"
    if not completed and failed:
        status = "failed"

    return {
        "results": results,
        "status": status,
        "messages": [
            {
                "role": "assistant",
                "content": (
                    f"Aggregated {len(completed)} completed, {len(failed)} failed results."
                ),
            }
        ],
    }
