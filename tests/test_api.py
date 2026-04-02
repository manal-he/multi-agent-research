"""Tests de l'API FastAPI."""

import pytest
from httpx import AsyncClient, ASGITransport
from app.api import app


@pytest.mark.asyncio
async def test_health():
    """Test l'endpoint /health."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_start_research():
    """Test le lancement d'une recherche."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/research", json={"query": "test query"})
    assert response.status_code == 200
    data = response.json()
    assert "task_id" in data


@pytest.mark.asyncio
async def test_get_status_not_found():
    """Test statut d'une tache inexistante."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/research/nonexistent/status")
    assert response.status_code == 404
