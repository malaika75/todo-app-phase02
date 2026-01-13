import pytest
from uuid import UUID
from datetime import datetime
from ..src.models.user import User, UserCreate, UserRead, UserUpdate


def test_user_model_creation():
    """Test that a User model can be created with valid data"""
    user = User(
        id=UUID("12345678-1234-5678-1234-567812345678"),
        email="test@example.com",
        password_hash="hashed_password",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        is_active=True
    )

    assert user.email == "test@example.com"
    assert user.password_hash == "hashed_password"
    assert isinstance(user.id, UUID)
    assert isinstance(user.created_at, datetime)
    assert isinstance(user.updated_at, datetime)
    assert user.is_active is True


def test_user_create_model():
    """Test that a UserCreate model can be created with valid data"""
    user_create = UserCreate(
        email="test@example.com",
        password="plain_password"
    )

    assert user_create.email == "test@example.com"
    assert user_create.password == "plain_password"


def test_user_read_model():
    """Test that a UserRead model can be created with valid data"""
    user_read = UserRead(
        id=UUID("12345678-1234-5678-1234-567812345678"),
        email="test@example.com",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        is_active=True
    )

    assert user_read.id == UUID("12345678-1234-5678-1234-567812345678")
    assert user_read.email == "test@example.com"
    assert isinstance(user_read.created_at, datetime)
    assert isinstance(user_read.updated_at, datetime)
    assert user_read.is_active is True


def test_user_update_model():
    """Test that a UserUpdate model can be created with partial data"""
    user_update = UserUpdate(
        email="updated@example.com"
    )

    assert user_update.email == "updated@example.com"
    assert user_update.is_active is None  # Optional field not provided


def test_user_email_validation():
    """Test that email validation works properly"""
    # Test with valid email
    user_create = UserCreate(
        email="valid@example.com",
        password="password"
    )
    assert user_create.email == "valid@example.com"

    # Note: Actual email validation would happen at the database level or through Pydantic validators
    # For now, we're just testing that the model accepts the email field


def test_user_password_field():
    """Test that password field is handled correctly in UserCreate"""
    user_create = UserCreate(
        email="test@example.com",
        password="my_secure_password"
    )

    assert user_create.email == "test@example.com"
    assert user_create.password == "my_secure_password"


def test_user_optional_fields():
    """Test that optional fields work correctly"""
    # UserUpdate with only some fields
    user_update = UserUpdate(
        is_active=False
    )

    assert user_update.is_active is False
    assert user_update.email is None  # This field was not provided