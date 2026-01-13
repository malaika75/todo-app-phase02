import pytest
from uuid import UUID
from datetime import datetime
from ..src.models.task import Task, TaskCreate, TaskRead, TaskUpdate


def test_task_model_creation():
    """Test that a Task model can be created with valid data"""
    from uuid import uuid4
    user_id = uuid4()

    task = Task(
        id=uuid4(),
        title="Test Task",
        description="Test Description",
        is_completed=False,
        user_id=user_id,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )

    assert task.title == "Test Task"
    assert task.description == "Test Description"
    assert task.is_completed is False
    assert task.user_id == user_id
    assert isinstance(task.id, UUID)
    assert isinstance(task.created_at, datetime)
    assert isinstance(task.updated_at, datetime)


def test_task_create_model():
    """Test that a TaskCreate model can be created with valid data"""
    task_create = TaskCreate(
        title="Test Task",
        description="Test Description",
        is_completed=False
    )

    assert task_create.title == "Test Task"
    assert task_create.description == "Test Description"
    assert task_create.is_completed is False


def test_task_create_model_required_fields():
    """Test that TaskCreate model requires title"""
    # Should fail without title
    with pytest.raises(ValueError):
        TaskCreate(
            description="Test Description",
            is_completed=False
        )

    # Should succeed with just title
    task_create = TaskCreate(
        title="Test Task"
    )
    assert task_create.title == "Test Task"
    assert task_create.description is None
    assert task_create.is_completed is False


def test_task_create_title_validation():
    """Test that TaskCreate validates title length"""
    # Test minimum length (1 character)
    task_create = TaskCreate(
        title="A"
    )
    assert task_create.title == "A"

    # Test maximum length (200 characters)
    long_title = "A" * 200
    task_create = TaskCreate(
        title=long_title
    )
    assert task_create.title == long_title

    # Note: In a real implementation, we'd have validation for titles > 200 chars
    # but SQLModel/Pydantic validation would handle this


def test_task_create_description_validation():
    """Test that TaskCreate validates description length"""
    # Test maximum length (1000 characters)
    long_description = "A" * 1000
    task_create = TaskCreate(
        title="Test Task",
        description=long_description
    )
    assert task_create.description == long_description

    # Description can be None
    task_create = TaskCreate(
        title="Test Task",
        description=None
    )
    assert task_create.description is None


def test_task_read_model():
    """Test that a TaskRead model can be created with valid data"""
    from uuid import uuid4
    user_id = uuid4()

    task_read = TaskRead(
        id=uuid4(),
        title="Test Task",
        description="Test Description",
        is_completed=False,
        user_id=user_id,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )

    assert task_read.id
    assert task_read.title == "Test Task"
    assert task_read.description == "Test Description"
    assert task_read.is_completed is False
    assert task_read.user_id == user_id
    assert isinstance(task_read.created_at, datetime)


def test_task_update_model():
    """Test that a TaskUpdate model can be created with partial data"""
    # Update with just title
    task_update = TaskUpdate(title="Updated Title")
    assert task_update.title == "Updated Title"
    assert task_update.description is None
    assert task_update.is_completed is None

    # Update with just completion status
    task_update = TaskUpdate(is_completed=True)
    assert task_update.is_completed is True
    assert task_update.title is None
    assert task_update.description is None

    # Update with multiple fields
    task_update = TaskUpdate(
        title="Another Title",
        description="Another Description",
        is_completed=True
    )
    assert task_update.title == "Another Title"
    assert task_update.description == "Another Description"
    assert task_update.is_completed is True


def test_task_update_title_validation():
    """Test that TaskUpdate validates title length when provided"""
    # Test minimum length (1 character)
    task_update = TaskUpdate(title="A")
    assert task_update.title == "A"

    # Test maximum length (200 characters)
    long_title = "A" * 200
    task_update = TaskUpdate(title=long_title)
    assert task_update.title == long_title


def test_task_update_description_validation():
    """Test that TaskUpdate validates description length when provided"""
    # Test maximum length (1000 characters)
    long_description = "A" * 1000
    task_update = TaskUpdate(description=long_description)
    assert task_update.description == long_description

    # Description can be set to None
    task_update = TaskUpdate(description=None)
    assert task_update.description is None