"""FastAPI router with swarm orchestration endpoints."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, FastAPI

from src.api.models import HealthResponse, SwarmStatusResponse, TaskRequest, TaskResponse
from src.core.lifecycle import AgentLifecycle

router = APIRouter()

# Application-level state
_lifecycle = AgentLifecycle()
_task_count = 0


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.

    Returns:
        Configured FastAPI application instance.
    """
    app = FastAPI(
        title="Agent Swarm Orchestrator",
        description="Framework for orchestrating agent swarms.",
        version="0.1.0",
    )
    app.include_router(router)
    return app


@router.post("/tasks", response_model=TaskResponse)
async def create_task(request: TaskRequest) -> TaskResponse:
    """Create a new task for the swarm to process.

    Args:
        request: The task creation request.

    Returns:
        Task creation response with ID and status.
    """
    global _task_count
    task_id = str(uuid.uuid4())
    _task_count += 1

    return TaskResponse(
        task_id=task_id,
        status="accepted",
        message=f"Task '{request.task}' accepted for processing.",
    )


@router.get("/swarm/status", response_model=SwarmStatusResponse)
async def swarm_status() -> SwarmStatusResponse:
    """Get the current swarm status.

    Returns:
        Current swarm status with active agents and task count.
    """
    return SwarmStatusResponse(
        active_agents=_lifecycle.get_active(),
        total_tasks_processed=_task_count,
        status="running",
    )


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Health check endpoint.

    Returns:
        Health status and version information.
    """
    return HealthResponse(status="healthy", version="0.1.0")
