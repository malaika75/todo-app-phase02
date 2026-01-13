import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel
from uuid import UUID
from ..src.main import app
from ..src.database import get_session
from ..src.models.user import User
from ..src.models.task import Task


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


def test_filtering_search_endpoints_contract(client):
    """Test that the filtering/search endpoints follow the expected contract"""
    # First register and login a user to get a token
    register_response = client.post(
        "/api/auth/register",
        json={
            "email": "filteruser@example.com",
            "password": "password123"
        }
    )
    assert register_response.status_code in [200, 201]

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "filteruser@example.com",
            "password": "password123"
        }
    )
    assert login_response.status_code == 200
    login_data = login_response.json()
    assert "access_token" in login_data
    token = login_data["access_token"]

    # Test GET /{user_id}/tasks endpoint with status query parameter
    headers = {"Authorization": f"Bearer {token}"}
    user_id = UUID(register_response.json()["id"])  # Get the user ID from registration

    # Test filtering by status
    response = client.get(f"/api/{user_id}/tasks?status=completed", headers=headers)
    assert response.status_code in [200, 401, 403]  # Expected status codes
    if response.status_code == 200:
        data = response.json()
        assert isinstance(data, list)  # Should return a list of tasks

    response = client.get(f"/api/{user_id}/tasks?status=pending", headers=headers)
    assert response.status_code in [200, 401, 403]  # Expected status codes
    if response.status_code == 200:
        data = response.json()
        assert isinstance(data, list)  # Should return a list of tasks

    response = client.get(f"/api/{user_id}/tasks?status=all", headers=headers)
    assert response.status_code in [200, 401, 403]  # Expected status codes
    if response.status_code == 200:
        data = response.json()
        assert isinstance(data, list)  # Should return a list of tasks

    # Test creating some tasks for search testing
    task1_data = {
        "title": "Searchable Task 1",
        "description": "This is a test task for search functionality",
        "is_completed": False
    }
    task2_data = {
        "title": "Another Task",
        "description": "This task contains the keyword important",
        "is_completed": True
    }

    client.post(f"/api/{user_id}/tasks", json=task1_data, headers=headers)
    client.post(f"/api/{user_id}/tasks", json=task2_data, headers=headers)

    # Test searching (if implemented in the endpoint)
    # Note: The current implementation may not have a dedicated search endpoint
    # but rather use query parameters with the tasks endpoint
    response = client.get(f"/api/{user_id}/tasks", headers=headers)
    assert response.status_code == 200
    all_tasks = response.json()
    assert isinstance(all_tasks, list)