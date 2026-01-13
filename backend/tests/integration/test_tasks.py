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


def test_full_task_crud_operations(client):
    """Test the complete task CRUD flow"""
    # First register and login a user
    register_response = client.post(
        "/api/auth/register",
        json={
            "email": "cruduser@example.com",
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
            "email": "cruduser@example.com",
            "password": "password123"
        }
    )
    assert login_response.status_code == 200
    login_data = login_response.json()
    assert "access_token" in login_data
    token = login_data["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # CREATE: Create a new task
    task_data = {
        "title": "Test CRUD Task",
        "description": "This is a test task for CRUD operations",
        "is_completed": False
    }
    create_response = client.post(f"/api/{user_id}/tasks", json=task_data, headers=headers)
    assert create_response.status_code in [200, 201]
    created_task = create_response.json()
    assert "id" in created_task
    assert created_task["title"] == "Test CRUD Task"
    assert created_task["description"] == "This is a test task for CRUD operations"
    assert created_task["is_completed"] is False
    task_id = created_task["id"]

    # READ: Get the list of tasks
    read_list_response = client.get(f"/api/{user_id}/tasks", headers=headers)
    assert read_list_response.status_code == 200
    tasks_list = read_list_response.json()
    assert len(tasks_list) == 1
    assert tasks_list[0]["id"] == task_id

    # READ: Get the specific task
    read_single_response = client.get(f"/api/{user_id}/tasks/{task_id}", headers=headers)
    assert read_single_response.status_code == 200
    read_task = read_single_response.json()
    assert read_task["id"] == task_id
    assert read_task["title"] == "Test CRUD Task"

    # UPDATE: Update the task
    update_data = {
        "title": "Updated CRUD Task",
        "description": "This task has been updated",
        "is_completed": True
    }
    update_response = client.put(f"/api/{user_id}/tasks/{task_id}", json=update_data, headers=headers)
    assert update_response.status_code == 200
    updated_task = update_response.json()
    assert updated_task["id"] == task_id
    assert updated_task["title"] == "Updated CRUD Task"
    assert updated_task["description"] == "This task has been updated"
    assert updated_task["is_completed"] is True

    # DELETE: Delete the task
    delete_response = client.delete(f"/api/{user_id}/tasks/{task_id}", headers=headers)
    assert delete_response.status_code in [200, 204]

    # VERIFY: Task is actually deleted
    verify_response = client.get(f"/api/{user_id}/tasks/{task_id}", headers=headers)
    assert verify_response.status_code == 404


def test_task_authorization(client):
    """Test that users can only access their own tasks"""
    # Register first user
    user1_register = client.post(
        "/api/auth/register",
        json={
            "email": "user1@example.com",
            "password": "password123"
        }
    )
    assert user1_register.status_code in [200, 201]
    user1_data = user1_register.json()
    user1_id = user1_data["id"]

    # Register second user
    user2_register = client.post(
        "/api/auth/register",
        json={
            "email": "user2@example.com",
            "password": "password123"
        }
    )
    assert user2_register.status_code in [200, 201]
    user2_data = user2_register.json()
    user2_id = user2_data["id"]

    # Login as user1 and create a task
    user1_login = client.post(
        "/api/auth/login",
        json={
            "email": "user1@example.com",
            "password": "password123"
        }
    )
    user1_token = user1_login.json()["access_token"]
    user1_headers = {"Authorization": f"Bearer {user1_token}"}

    task_data = {
        "title": "User1's Task",
        "description": "This belongs to user1",
        "is_completed": False
    }
    create_response = client.post(f"/api/{user1_id}/tasks", json=task_data, headers=user1_headers)
    assert create_response.status_code in [200, 201]
    task_data = create_response.json()
    task_id = task_data["id"]

    # Login as user2
    user2_login = client.post(
        "/api/auth/login",
        json={
            "email": "user2@example.com",
            "password": "password123"
        }
    )
    user2_token = user2_login.json()["access_token"]
    user2_headers = {"Authorization": f"Bearer {user2_token}"}

    # Verify user2 cannot access user1's task
    unauthorized_response = client.get(f"/api/{user1_id}/tasks/{task_id}", headers=user2_headers)
    assert unauthorized_response.status_code == 403  # Forbidden

    # Verify user2 cannot update user1's task
    update_response = client.put(
        f"/api/{user1_id}/tasks/{task_id}",
        json={"title": "Hacked task"},
        headers=user2_headers
    )
    assert update_response.status_code == 403  # Forbidden

    # Verify user2 cannot delete user1's task
    delete_response = client.delete(f"/api/{user1_id}/tasks/{task_id}", headers=user2_headers)
    assert delete_response.status_code == 403  # Forbidden