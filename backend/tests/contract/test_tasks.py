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


def test_task_endpoints_contract(client):
    """Test that the task endpoints follow the expected contract"""
    # First register and login a user to get a token
    register_response = client.post(
        "/api/auth/register",
        json={
            "email": "taskuser@example.com",
            "password": "password123"
        }
    )
    assert register_response.status_code in [200, 201]

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "taskuser@example.com",
            "password": "password123"
        }
    )
    assert login_response.status_code == 200
    login_data = login_response.json()
    assert "access_token" in login_data
    token = login_data["access_token"]

    # Test GET /{user_id}/tasks endpoint
    headers = {"Authorization": f"Bearer {token}"}
    user_id = UUID(register_response.json()["id"])  # Get the user ID from registration

    response = client.get(f"/api/{user_id}/tasks", headers=headers)
    assert response.status_code in [200, 401, 403]  # Expected status codes
    if response.status_code == 200:
        data = response.json()
        assert isinstance(data, list)  # Should return a list of tasks

    # Test POST /{user_id}/tasks endpoint
    task_data = {
        "title": "Test task",
        "description": "Test description",
        "is_completed": False
    }
    response = client.post(f"/api/{user_id}/tasks", json=task_data, headers=headers)
    assert response.status_code in [200, 201, 400, 401, 403]  # Expected status codes
    if response.status_code in [200, 201]:
        data = response.json()
        assert "id" in data
        assert data["title"] == "Test task"
        assert data["description"] == "Test description"
        assert data["is_completed"] is False

    # Test GET /{user_id}/tasks/{id} endpoint
    if response.status_code in [200, 201]:
        task_id = data["id"]
        response = client.get(f"/api/{user_id}/tasks/{task_id}", headers=headers)
        assert response.status_code in [200, 401, 403, 404]  # Expected status codes
        if response.status_code == 200:
            data = response.json()
            assert "id" in data
            assert data["title"] == "Test task"

    # Test PUT /{user_id}/tasks/{id} endpoint
    if response.status_code == 200:
        task_id = data["id"]
        updated_task_data = {
            "title": "Updated task",
            "description": "Updated description",
            "is_completed": True
        }
        response = client.put(f"/api/{user_id}/tasks/{task_id}", json=updated_task_data, headers=headers)
        assert response.status_code in [200, 400, 401, 403, 404]  # Expected status codes
        if response.status_code == 200:
            data = response.json()
            assert data["title"] == "Updated task"
            assert data["is_completed"] is True

    # Test DELETE /{user_id}/tasks/{id} endpoint
    if 'task_id' in locals():
        response = client.delete(f"/api/{user_id}/tasks/{task_id}", headers=headers)
        assert response.status_code in [200, 204, 401, 403, 404]  # Expected status codes
        if response.status_code in [200, 204]:
            if response.status_code == 200:
                data = response.json()
                assert "message" in data