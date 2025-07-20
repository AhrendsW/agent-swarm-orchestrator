"""Pydantic request/response models for the API."""

from __future__ import annotations

from pydantic import BaseModel, Field


class TaskRequest(BaseModel):
    """Request model for creating a new task."""

    task: str = Field(..., description="The task description to execute.")
    workers: list[str] | None = Field(
        default=None, description="Optional list of specific workers to use."
    )
    max_iterations: int = Field(default=3, ge=1, le=10, description="Maximum iterations.")


class TaskResponse(BaseModel):
    """Response model for task creation."""

    task_id: str
    status: str
    message: str


class SwarmStatusResponse(BaseModel):
    """Response model for swarm status."""

    active_agents: list[str]
    total_tasks_processed: int
    status: str


class HealthResponse(BaseModel):
    """Response model for health check."""

    status: str
    version: str
