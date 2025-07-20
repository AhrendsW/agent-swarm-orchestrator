"""Tests for the CLI interface."""

from __future__ import annotations

from typer.testing import CliRunner

from src.cli import app

runner = CliRunner()


class TestCLIHelp:
    """Tests for CLI --help output."""

    def test_help_shows_commands(self) -> None:
        """--help should list available commands."""
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "run" in result.output
        assert "status" in result.output
        assert "agents" in result.output


class TestCLIAgents:
    """Tests for the agents command."""

    def test_agents_command(self) -> None:
        """agents command should list registered agents."""
        result = runner.invoke(app, ["agents"])
        assert result.exit_code == 0
        assert "Registered agents" in result.output


class TestCLIStatus:
    """Tests for the status command."""

    def test_status_command(self) -> None:
        """status command should show swarm status."""
        result = runner.invoke(app, ["status"])
        assert result.exit_code == 0
        assert "Swarm Status" in result.output
        assert "Active agents" in result.output

    def test_status_shows_task_count(self) -> None:
        """status command should show tasks processed count."""
        result = runner.invoke(app, ["status"])
        assert result.exit_code == 0
        assert "Tasks processed" in result.output


class TestCLIRun:
    """Tests for the run command."""

    def test_run_with_task(self) -> None:
        """run --task should accept and echo the task."""
        result = runner.invoke(app, ["run", "--task", "Analyze data"])
        assert result.exit_code == 0
        assert "Analyze data" in result.output
        assert "submitted" in result.output.lower()

    def test_run_without_task_fails(self) -> None:
        """run without --task should fail."""
        result = runner.invoke(app, ["run"])
        assert result.exit_code != 0
