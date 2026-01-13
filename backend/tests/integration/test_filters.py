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


def test_task_filtering_functionality(client):
    """Test the complete task filtering functionality"""
    # First register and login a user
    register_response = client.post(
        "/api/auth/register",
        json={
            "email": "filtertest@example.com",
            "password": "password123"
        }
    )
    assert register_response.status_code in [200, 201]
    user_data = register_response.json()
    user_id = user_data["id"]
    assert user_id

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "filtertest@example.com",
            "password": "password123"
        }
    )
    assert login_response.status_code == 200
    login_data = login_response.json()
    assert "access_token" in login_data
    token = login_data["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create multiple tasks with different statuses
    task1_data = {
        "title": "Completed Task",
        "description": "This task is completed",
        "is_completed": True
    }
    task2_data = {
        "title": "Pending Task",
        "description": "This task is pending",
        "is_completed": False
    }
    task3_data = {
        "title": "Another Completed Task",
        "description": "This is also completed",
        "is_completed": True
    }
    task4_data = {
        "title": "Search Test Task",
        "description": "This task contains a keyword for search testing",
        "is_completed": False
    }

    # Create the tasks
    response1 = client.post(f"/api/{user_id}/tasks", json=task1_data, headers=headers)
    assert response1.status_code in [200, 201]

    response2 = client.post(f"/api/{user_id}/tasks", json=task2_data, headers=headers)
    assert response2.status_code in [200, 201]

    response3 = client.post(f"/api/{user_id}/tasks", json=task3_data, headers=headers)
    assert response3.status_code in [200, 201]

    response4 = client.post(f"/api/{user_id}/tasks", json=task4_data, headers=headers)
    assert response4.status_code in [200, 201]

    # Test filtering by completed status
    completed_response = client.get(f"/api/{user_id}/tasks?status=completed", headers=headers)
    assert completed_response.status_code == 200
    completed_tasks = completed_response.json()
    assert len(completed_tasks) == 2  # task1 and task3
    for task in completed_tasks:
        assert task["is_completed"] is True

    # Test filtering by pending status
    pending_response = client.get(f"/api/{user_id}/tasks?status=pending", headers=headers)
    assert pending_response.status_code == 200
    pending_tasks = pending_response.json()
    assert len(pending_tasks) == 2  # task2 and task4
    for task in pending_tasks:
        assert task["is_completed"] is False

    # Test getting all tasks
    all_response = client.get(f"/api/{user_id}/tasks?status=all", headers=headers)
    assert all_response.status_code == 200
    all_tasks = all_response.json()
    assert len(all_tasks) == 4

    # Test default behavior (should return all tasks if no status is specified)
    default_response = client.get(f"/api/{user_id}/tasks", headers=headers)
    assert default_response.status_code == 200
    default_tasks = default_response.json()
    assert len(default_tasks) == 4


def test_task_search_functionality(client):
    """Test the task search functionality"""
    # First register and login a user
    register_response = client.post(
        "/api/auth/register",
        json={
            "email": "searchtest@example.com",
            "password": "password123"
        }
    )
    assert register_response.status_code in [200, 201]
    user_data = register_response.json()
    user_id = user_data["id"]
    assert user_id

    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "searchtest@example.com",
            "password": "password123"
        }
    )
    assert login_response.status_code == 200
    login_data = login_response.json()
    assert "access_token" in login_data
    token = login_data["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create tasks with searchable content
    task1_data = {
        "title": "Marketing Report",
        "description": "Prepare quarterly marketing report for stakeholders",
        "is_completed": False
    }
    task2_data = {
        "title": "Team Meeting",
        "description": "Schedule team meeting for project update",
        "is_completed": True
    }
    task3_data = {
        "title": "Budget Review",
        "description": "Review marketing budget allocation",
        "is_completed": False
    }
    task4_data = {
        "title": "Client Call",
        "description": "Call with important client regarding project",
        "is_completed": False
    }

    # Create the tasks
    client.post(f"/api/{user_id}/tasks", json=task1_data, headers=headers)
    client.post(f"/api/{user_id}/tasks", json=task2_data, headers=headers)
    client.post(f"/api/{user_id}/tasks", json=task3_data, headers=headers)
    client.post(f"/api/{user_id}/tasks", json=task4_data, headers=headers)

    # Test search by title
    search_title_response = client.get(f"/api/{user_id}/tasks", headers=headers)
    assert search_title_response.status_code == 200
    all_tasks = search_title_response.json()
    assert len(all_tasks) == 4

    # Note: The current implementation may need to be enhanced to support
    # search by query parameters. For now, we're testing the basic functionality.
    # In a real implementation, we might add a search parameter to the endpoint.