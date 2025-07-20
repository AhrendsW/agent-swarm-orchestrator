"""Performance tracking for agent metrics."""

from __future__ import annotations

import statistics
from typing import Any

import structlog

logger = structlog.get_logger()


class PerformanceTracker:
    """Tracks performance metrics for agents in the swarm."""

    def __init__(self) -> None:
        self._metrics: dict[str, dict[str, list[float]]] = {}

    def record(self, agent: str, metric: str, value: float) -> None:
        """Record a metric value for an agent.

        Args:
            agent: The agent name.
            metric: The metric name (e.g., 'latency', 'tokens').
            value: The numeric value to record.
        """
        if agent not in self._metrics:
            self._metrics[agent] = {}
        if metric not in self._metrics[agent]:
            self._metrics[agent][metric] = []
        self._metrics[agent][metric].append(value)
        logger.debug("metric_recorded", agent=agent, metric=metric, value=value)

    def get_stats(self, agent: str) -> dict[str, Any]:
        """Get statistics for a specific agent.

        Args:
            agent: The agent name.

        Returns:
            Dictionary of metric statistics for the agent.
        """
        agent_metrics = self._metrics.get(agent, {})
        stats: dict[str, Any] = {}

        for metric, values in agent_metrics.items():
            stats[metric] = {
                "count": len(values),
                "mean": statistics.mean(values) if values else 0,
                "min": min(values) if values else 0,
                "max": max(values) if values else 0,
            }
            if len(values) >= 2:
                stats[metric]["stdev"] = statistics.stdev(values)

        return stats

    def get_summary(self) -> dict[str, Any]:
        """Get a summary of all agent metrics.

        Returns:
            Dictionary mapping agent names to their metric statistics.
        """
        return {agent: self.get_stats(agent) for agent in self._metrics}
