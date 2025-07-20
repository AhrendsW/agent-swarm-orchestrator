"""Swarm state definition."""

from __future__ import annotations

from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


class SwarmState(TypedDict):
    """State for the agent swarm graph.

    Attributes:
        messages: Conversation messages with add_messages reducer.
        tasks: List of task dictionaries to be processed.
        results: List of result dictionaries from workers.
        active_agents: List of currently active agent names.
        iteration: Current iteration count.
        status: Current swarm status string.
    """

    messages: Annotated[list, add_messages]
    tasks: list[dict[str, Any]]
    results: list[dict[str, Any]]
    active_agents: list[str]
    iteration: int
    status: str
