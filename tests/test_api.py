"""Tests for the FastAPI endpoints."""

from __future__ import annotations

import pytest
from httpx import ASGITransport, AsyncClient

from src.api.routes import create_app


@pytest.fixture
def app():
    """Provide a fresh FastAPI app instance."""
    return create_app()


@pytest.fixture
async def client(app):
    """Provide an async HTTP client for testing."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


class TestHealthEndpoint:
    """Tests for the /health endpoint."""

    @pytest.mark.asyncio
    async def test_health_returns_200(self, client: AsyncClient) -> None:
        """Health endpoint should return 200."""
        response = await client.get("/health")
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_health_response_body(self, client: AsyncClient) -> None:
        """Health endpoint should return status and version."""
        response = await client.get("/health")
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data


class TestTaskEndpoint:
    """Tests for the /tasks endpoint."""

    @pytest.mark.asyncio
    async def test_create_task_success(self, client: AsyncClient) -> None:
        """Creating a task should return 200 with task_id."""
        response = await client.post("/tasks", json={"task": "Analyze data"})
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert data["status"] == "accepted"

    @pytest.mark.asyncio
    async def test_create_task_validation_error(self, client: AsyncClient) -> None:
        """Creating a task without required field should fail validation."""
        response = await client.post("/tasks", json={})
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_task_with_workers(self, client: AsyncClient) -> None:
        """Creating a task with specific workers should succeed."""
        response = await client.post(
            "/tasks",
            json={"task": "Research topic", "workers": ["researcher"]},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "accepted"


class TestSwarmStatusEndpoint:
    """Tests for the /swarm/status endpoint."""

    @pytest.mark.asyncio
    async def test_swarm_status_returns_200(self, client: AsyncClient) -> None:
        """Swarm status endpoint should return 200."""
        response = await client.get("/swarm/status")
        assert response.status_code == 200
        data = response.json()
        assert "active_agents" in data
        assert "status" in data
