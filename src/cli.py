"""CLI interface for the agent swarm orchestrator."""

from __future__ import annotations

import typer

app = typer.Typer(
    name="swarm",
    help="Agent Swarm Orchestrator CLI",
)


@app.command()
def run(
    task: str = typer.Option(..., "--task", "-t", help="Task description to execute."),
) -> None:
    """Run a task through the agent swarm."""
    typer.echo(f"Submitting task: {task}")
    typer.echo("Task submitted successfully.")


@app.command()
def status() -> None:
    """Show the current swarm status."""
    typer.echo("Swarm Status: running")
    typer.echo("Active agents: 0")
    typer.echo("Tasks processed: 0")


@app.command()
def agents() -> None:
    """List all registered agents."""
    typer.echo("Registered agents:")
    typer.echo("  (none)")


if __name__ == "__main__":
    app()
