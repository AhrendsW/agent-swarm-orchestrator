"""Tests for the tool registry."""

from __future__ import annotations

from src.tools.registry import ToolRegistry


class TestToolRegistryRegister:
    """Tests for register and get."""

    def test_register_and_get(self, tool_registry: ToolRegistry) -> None:
        """Registering a tool should make it retrievable by name."""

        def my_tool() -> str:
            return "result"

        tool_registry.register("my_tool", my_tool)
        assert tool_registry.get("my_tool") is my_tool

    def test_register_overwrites(self, tool_registry: ToolRegistry) -> None:
        """Re-registering the same name should overwrite the tool."""
        tool_a = lambda: "a"  # noqa: E731
        tool_b = lambda: "b"  # noqa: E731
        tool_registry.register("t", tool_a)
        tool_registry.register("t", tool_b)
        assert tool_registry.get("t") is tool_b


class TestToolRegistryGet:
    """Tests for get behavior."""

    def test_get_unknown_tool_returns_none(self, tool_registry: ToolRegistry) -> None:
        """Getting an unregistered tool should return None."""
        assert tool_registry.get("nonexistent") is None

    def test_get_returns_correct_tool(self, tool_registry: ToolRegistry) -> None:
        """get should return the specific tool registered under that name."""
        tool_x = lambda: "x"  # noqa: E731
        tool_y = lambda: "y"  # noqa: E731
        tool_registry.register("x", tool_x)
        tool_registry.register("y", tool_y)
        assert tool_registry.get("x") is tool_x
        assert tool_registry.get("y") is tool_y


class TestToolRegistryListTools:
    """Tests for list_tools."""

    def test_list_tools_empty(self, tool_registry: ToolRegistry) -> None:
        """list_tools should return empty list when no tools registered."""
        assert tool_registry.list_tools() == []

    def test_list_tools_returns_all(self, tool_registry: ToolRegistry) -> None:
        """list_tools should return all registered tool names."""
        tool_registry.register("search", lambda: None)
        tool_registry.register("calculate", lambda: None)
        tool_registry.register("summarize", lambda: None)
        names = tool_registry.list_tools()
        assert set(names) == {"search", "calculate", "summarize"}

    def test_list_tools_after_overwrite(self, tool_registry: ToolRegistry) -> None:
        """Overwriting a tool should not duplicate its name in the list."""
        tool_registry.register("t", lambda: "a")
        tool_registry.register("t", lambda: "b")
        assert tool_registry.list_tools() == ["t"]
