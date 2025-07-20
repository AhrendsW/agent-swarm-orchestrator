"""Tests for the performance tracker."""

from __future__ import annotations

from src.metrics.tracker import PerformanceTracker


class TestPerformanceTrackerRecord:
    """Tests for recording metrics."""

    def test_record_creates_agent_entry(self, tracker: PerformanceTracker) -> None:
        """Recording should create an entry for the agent."""
        tracker.record("agent_a", "latency", 1.5)
        stats = tracker.get_stats("agent_a")
        assert "latency" in stats

    def test_record_multiple_values(self, tracker: PerformanceTracker) -> None:
        """Recording multiple values should accumulate them."""
        tracker.record("agent_a", "latency", 1.0)
        tracker.record("agent_a", "latency", 2.0)
        tracker.record("agent_a", "latency", 3.0)
        stats = tracker.get_stats("agent_a")
        assert stats["latency"]["count"] == 3
        assert stats["latency"]["mean"] == 2.0
        assert stats["latency"]["min"] == 1.0
        assert stats["latency"]["max"] == 3.0


class TestPerformanceTrackerGetStats:
    """Tests for get_stats."""

    def test_get_stats_unknown_agent(self, tracker: PerformanceTracker) -> None:
        """get_stats should return empty dict for unknown agent."""
        stats = tracker.get_stats("nonexistent")
        assert stats == {}

    def test_get_stats_with_multiple_metrics(self, tracker: PerformanceTracker) -> None:
        """get_stats should return stats for all metrics of an agent."""
        tracker.record("agent_a", "latency", 1.0)
        tracker.record("agent_a", "latency", 2.0)
        tracker.record("agent_a", "tokens", 100.0)
        tracker.record("agent_a", "tokens", 200.0)
        stats = tracker.get_stats("agent_a")
        assert "latency" in stats
        assert "tokens" in stats
        assert stats["latency"]["count"] == 2
        assert stats["tokens"]["mean"] == 150.0

    def test_get_stats_includes_stdev(self, tracker: PerformanceTracker) -> None:
        """get_stats should include stdev when there are 2+ values."""
        tracker.record("agent_a", "latency", 1.0)
        tracker.record("agent_a", "latency", 3.0)
        stats = tracker.get_stats("agent_a")
        assert "stdev" in stats["latency"]
        assert stats["latency"]["stdev"] > 0

    def test_get_stats_no_stdev_for_single_value(self, tracker: PerformanceTracker) -> None:
        """get_stats should not include stdev for a single value."""
        tracker.record("agent_a", "latency", 5.0)
        stats = tracker.get_stats("agent_a")
        assert "stdev" not in stats["latency"]


class TestPerformanceTrackerGetSummary:
    """Tests for get_summary."""

    def test_get_summary_empty_tracker(self, tracker: PerformanceTracker) -> None:
        """get_summary should return empty dict for empty tracker."""
        summary = tracker.get_summary()
        assert summary == {}

    def test_get_summary_multiple_agents(self, tracker: PerformanceTracker) -> None:
        """get_summary should return stats for all agents."""
        tracker.record("agent_a", "latency", 1.0)
        tracker.record("agent_b", "latency", 2.0)
        tracker.record("agent_c", "tokens", 50.0)
        summary = tracker.get_summary()
        assert "agent_a" in summary
        assert "agent_b" in summary
        assert "agent_c" in summary
        assert summary["agent_a"]["latency"]["mean"] == 1.0
        assert summary["agent_b"]["latency"]["mean"] == 2.0
        assert summary["agent_c"]["tokens"]["mean"] == 50.0
