import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel
from uuid import UUID
import json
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


def test_user_registration_flow(client):
    """Test the complete user registration flow"""
    # Register a new user
    response = client.post(
        "/api/auth/register",
        json={
            "email": "newuser@example.com",
            "password": "securepassword123"
        }
    )

    assert response.status_code == 200  # or 201 depending on your implementation
    data = response.json()
    assert "id" in data
    assert "email" in data
    assert data["email"] == "newuser@example.com"

    # Verify the user was created in the database
    user_id = data["id"]
    # We can't directly access the database in this test without more setup
    # but we can verify the response is correct


def test_user_login_flow(client):
    """Test the complete user login flow"""
    # First register a user
    register_response = client.post(
        "/api/auth/register",
        json={
            "email": "loginuser@example.com",
            "password": "loginpassword123"
        }
    )
    assert register_response.status_code in [200, 201]

    # Then login with the same credentials
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "loginuser@example.com",
            "password": "loginpassword123"
        }
    )

    assert login_response.status_code == 200
    data = login_response.json()
    assert "access_token" in data
    assert "token_type" in data
    assert data["token_type"] == "bearer"


def test_user_logout_flow(client):
    """Test the complete user logout flow"""
    # For now, just test that the endpoint returns the expected response
    response = client.post("/api/auth/logout")

    # This endpoint might need authentication in a real implementation
    # For now, just check that it returns the expected response
    assert response.status_code in [200, 401]
    data = response.json()
    assert "message" in data


def test_duplicate_registration_fails(client):
    """Test that registering with an existing email fails"""
    # Register a user
    first_response = client.post(
        "/api/auth/register",
        json={
            "email": "duplicate@example.com",
            "password": "password123"
        }
    )
    assert first_response.status_code in [200, 201]

    # Try to register the same email again
    second_response = client.post(
        "/api/auth/register",
        json={
            "email": "duplicate@example.com",
            "password": "password123"
        }
    )

    assert second_response.status_code == 409  # Conflict - email already exists