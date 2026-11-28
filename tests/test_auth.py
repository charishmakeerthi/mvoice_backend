"""Admin authentication, password hashing, and JWT token tests."""

from fastapi.testclient import TestClient
from app.core.config import settings


def test_admin_login_success(client: TestClient):
    """Test login with default admin credentials."""
    response = client.post(
        f"{settings.API_V1_STR}/auth/login",
        json={
            "username": settings.DEFAULT_ADMIN_USERNAME,
            "password": settings.DEFAULT_ADMIN_PASSWORD,
        },
    )
    assert response.status_code == 200
    res = response.json()
    assert res["success"] is True
    assert "access_token" in res["data"]
    assert res["data"]["token_type"] == "bearer"
    assert res["data"]["username"] == settings.DEFAULT_ADMIN_USERNAME
    assert res["data"]["role"] == "SUPER_ADMIN"


def test_admin_login_invalid_password(client: TestClient):
    """Test login with incorrect password returns 401."""
    response = client.post(
        f"{settings.API_V1_STR}/auth/login",
        json={
            "username": settings.DEFAULT_ADMIN_USERNAME,
            "password": "WrongPassword123!",
        },
    )
    assert response.status_code == 401
    res = response.json()
    assert res["success"] is False
    assert res["error_code"] == "UNAUTHORIZED"


def test_admin_login_unknown_user(client: TestClient):
    """Test login with non-existent username returns 401."""
    response = client.post(
        f"{settings.API_V1_STR}/auth/login",
        json={
            "username": "nonexistent_user",
            "password": "Password123!",
        },
    )
    assert response.status_code == 401
    res = response.json()
    assert res["success"] is False


def test_get_current_admin_profile(client: TestClient, auth_headers: dict):
    """Test fetching authenticated admin user profile."""
    response = client.get(
        f"{settings.API_V1_STR}/auth/me",
        headers=auth_headers,
    )
    assert response.status_code == 200
    res = response.json()
    assert res["success"] is True
    assert res["data"]["username"] == settings.DEFAULT_ADMIN_USERNAME
    assert res["data"]["email"] == settings.DEFAULT_ADMIN_EMAIL


def test_get_profile_unauthorized(client: TestClient):
    """Test accessing protected profile without auth header fails with 401."""
    response = client.get(f"{settings.API_V1_STR}/auth/me")
    assert response.status_code == 401
    res = response.json()
    assert res["success"] is False


def test_register_new_admin(client: TestClient, auth_headers: dict):
    """Test registering a new admin operator under SUPER_ADMIN."""
    response = client.post(
        f"{settings.API_V1_STR}/auth/register",
        headers=auth_headers,
        json={
            "username": "operator_gujarat",
            "email": "operator1@gsssb.gujarat.gov.in",
            "password": "OperatorSecurePass2026!",
            "full_name": "Call Center Operator 1",
            "role": "OPERATOR",
        },
    )
    assert response.status_code == 201
    res = response.json()
    assert res["success"] is True
    assert res["data"]["username"] == "operator_gujarat"
    assert res["data"]["role"] == "OPERATOR"


def test_register_duplicate_admin(client: TestClient, auth_headers: dict):
    """Test registering duplicate username returns 409 Conflict."""
    response = client.post(
        f"{settings.API_V1_STR}/auth/register",
        headers=auth_headers,
        json={
            "username": settings.DEFAULT_ADMIN_USERNAME,
            "email": "different_email@test.com",
            "password": "SomePassword123!",
            "full_name": "Duplicate Admin",
            "role": "ADMIN",
        },
    )
    assert response.status_code == 409
    res = response.json()
    assert res["success"] is False
    assert res["error_code"] == "CONFLICT"
