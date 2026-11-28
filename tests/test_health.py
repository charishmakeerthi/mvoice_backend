"""Health check and root API endpoint tests."""

from fastapi.testclient import TestClient
from app.core.config import settings


def test_root_endpoint(client: TestClient):
    """Test root `/` endpoint returns metadata and status."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == settings.PROJECT_NAME
    assert data["status"] == "RUNNING"
    assert "supported_languages" in data
    assert set(data["supported_languages"]) == {"gu", "hi", "en"}


def test_health_check_endpoint(client: TestClient):
    """Test `/api/v1/health` endpoint returns 200 and operational database status."""
    response = client.get(f"{settings.API_V1_STR}/health")
    assert response.status_code == 200
    res = response.json()
    assert res["success"] is True
    assert res["data"]["status"] == "OPERATIONAL"
    assert res["data"]["database_status"] == "healthy"
    assert res["data"]["version"] == settings.VERSION
