"""Tests for memory subsystems."""

from __future__ import annotations

import tempfile

from src.memory.relational import RelationalMemory
from src.memory.shared_state import SharedStateManager
from src.memory.vector_store import VectorMemory


class TestSharedStateManager:
    """Tests for the SharedStateManager."""

    def test_set_and_get(self, shared_state: SharedStateManager) -> None:
        """Should store and retrieve values by key."""
        shared_state.set("key1", "value1")
        assert shared_state.get("key1") == "value1"

    def test_get_missing_key(self, shared_state: SharedStateManager) -> None:
        """Should return None for missing keys."""
        assert shared_state.get("nonexistent") is None

    def test_get_all(self, shared_state: SharedStateManager) -> None:
        """Should return all stored key-value pairs."""
        shared_state.set("a", 1)
        shared_state.set("b", 2)
        all_state = shared_state.get_all()
        assert all_state == {"a": 1, "b": 2}

    def test_overwrite_value(self, shared_state: SharedStateManager) -> None:
        """Should overwrite existing values."""
        shared_state.set("key", "old")
        shared_state.set("key", "new")
        assert shared_state.get("key") == "new"

    def test_get_all_returns_copy(self, shared_state: SharedStateManager) -> None:
        """get_all should return a copy, not the internal store."""
        shared_state.set("x", 10)
        all_state = shared_state.get_all()
        all_state["y"] = 20
        assert shared_state.get("y") is None


class TestVectorMemory:
    """Tests for the VectorMemory."""

    def test_store_returns_id(self) -> None:
        """Storing a document should return a valid ID."""
        vm = VectorMemory(collection_name="test_store")
        doc_id = vm.store("Hello world", {"source": "test"})
        assert isinstance(doc_id, str)
        assert len(doc_id) > 0

    def test_search_returns_results(self) -> None:
        """Search should return stored documents."""
        vm = VectorMemory(collection_name="test_search")
        vm.store("The quick brown fox jumps over the lazy dog")
        vm.store("Python is a programming language")
        results = vm.search("fox", k=2)
        assert len(results) > 0
        assert "document" in results[0]
        assert "metadata" in results[0]
        assert "distance" in results[0]

    def test_search_empty_collection(self) -> None:
        """Search on empty collection should return empty list."""
        vm = VectorMemory(collection_name="test_empty")
        results = vm.search("anything", k=5)
        assert results == []


class TestRelationalMemory:
    """Tests for the RelationalMemory."""

    def test_store_and_get_history(self) -> None:
        """Should store results and retrieve history."""
        with tempfile.NamedTemporaryFile(suffix=".db") as f:
            rm = RelationalMemory(database_url=f"sqlite:///{f.name}")
            rm.store_result("agent1", "task1", "result1")
            rm.store_result("agent1", "task2", "result2")
            history = rm.get_history("agent1")
            assert len(history) == 2
            assert history[0]["task"] in ("task1", "task2")

    def test_get_history_empty(self) -> None:
        """Should return empty list for agent with no history."""
        with tempfile.NamedTemporaryFile(suffix=".db") as f:
            rm = RelationalMemory(database_url=f"sqlite:///{f.name}")
            history = rm.get_history("unknown_agent")
            assert history == []

    def test_store_result_returns_id(self) -> None:
        """store_result should return a positive integer ID."""
        with tempfile.NamedTemporaryFile(suffix=".db") as f:
            rm = RelationalMemory(database_url=f"sqlite:///{f.name}")
            record_id = rm.store_result("agent1", "task1", "result1")
            assert isinstance(record_id, int)
            assert record_id > 0
