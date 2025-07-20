"""Swarm graph construction using LangGraph."""

from __future__ import annotations

from typing import Any

import structlog
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from src.config import Settings
from src.core.agent_node import create_worker_node
from src.core.supervisor import create_supervisor_node, route_tasks
from src.swarm.dynamic import aggregate_results
from src.swarm.state import SwarmState

logger = structlog.get_logger()


def _should_continue(state: dict[str, Any]) -> str:
    """Determine whether to continue iterating or finish.

    Args:
        state: Current swarm state.

    Returns:
        'supervisor' to continue or '__end__' to finish.
    """
    iteration = state.get("iteration", 0)
    status = state.get("status", "")
    max_iterations = state.get("_max_iterations", 3)

    if iteration >= max_iterations:
        return END
    if status in ("completed", "failed"):
        return END
    return "supervisor"


def build_swarm_graph(
    workers: dict[str, dict[str, Any]] | None = None,
    settings: Settings | None = None,
) -> CompiledStateGraph:
    """Build and compile the swarm orchestration graph.

    Args:
        workers: Dictionary mapping worker names to their configs.
            Each config can have 'tools' and 'system_prompt' keys.
        settings: Application settings.

    Returns:
        A compiled LangGraph state graph.
    """
    if settings is None:
        settings = Settings()

    if workers is None:
        workers = {
            "researcher": {"system_prompt": "You are a research assistant."},
            "writer": {"system_prompt": "You are a writing assistant."},
        }

    worker_names = list(workers.keys())

    graph = StateGraph(SwarmState)

    # Add supervisor node
    supervisor_fn = create_supervisor_node(worker_names)
    graph.add_node("supervisor", supervisor_fn)  # type: ignore[call-overload]

    # Add worker nodes
    for name, config in workers.items():
        worker_fn = create_worker_node(
            name=name,
            tools=config.get("tools", []),
            system_prompt=config.get("system_prompt", "You are a helpful assistant."),
        )
        graph.add_node(name, worker_fn)  # type: ignore[call-overload]

    # Add aggregator node
    graph.add_node("aggregator", aggregate_results)  # type: ignore[call-overload,type-var]

    # Entry point: START -> supervisor
    graph.add_edge(START, "supervisor")

    # Supervisor dispatches to workers via conditional Send edges
    graph.add_conditional_edges("supervisor", route_tasks, worker_names)

    # Workers -> aggregator
    for name in worker_names:
        graph.add_edge(name, "aggregator")

    # Aggregator -> conditional: continue or end
    graph.add_conditional_edges(
        "aggregator",
        _should_continue,
        {"supervisor": "supervisor", END: END},
    )

    # Compile with memory checkpointer
    memory = MemorySaver()
    compiled = graph.compile(checkpointer=memory)

    logger.info("swarm_graph_built", workers=worker_names)
    return compiled
