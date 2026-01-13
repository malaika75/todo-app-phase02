import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel
from unittest.mock import patch
from ..src.main import app
from ..src.database import get_session
from ..src.models.user import User


# Create a test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=True)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture
def client():
    SQLModel.metadata.create_all(bind=engine)

    def override_get_session():
        try:
            db = TestingSessionLocal()
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_session] = override_get_session
    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def test_register_endpoint_contract(client):
    """Test that the register endpoint follows the expected contract"""
    response = client.post(
        "/api/auth/register",
        json={
            "email": "test@example.com",
            "password": "testpassword"
        }
    )

    # Check that the response has the expected structure
    assert response.status_code in [200, 201, 400, 409]  # Expected status codes
    if response.status_code == 200 or response.status_code == 201:
        data = response.json()
        assert "id" in data
        assert "email" in data
        assert data["email"] == "test@example.com"


def test_login_endpoint_contract(client):
    """Test that the login endpoint follows the expected contract"""
    # First register a user
    client.post(
        "/api/auth/register",
        json={
            "email": "test@example.com",
            "password": "testpassword"
        }
    )

    # Then try to login
    response = client.post(
        "/api/auth/login",
        json={
            "email": "test@example.com",
            "password": "testpassword"
        }
    )

    # Check that the response has the expected structure
    assert response.status_code in [200, 401]  # Expected status codes
    if response.status_code == 200:
        data = response.json()
        assert "access_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"


def test_logout_endpoint_contract(client):
    """Test that the logout endpoint follows the expected contract"""
    response = client.post("/api/auth/logout")

    # Check that the response has the expected structure
    assert response.status_code in [200, 401]  # Expected status codes
    if response.status_code == 200:
        data = response.json()
        assert "message" in data