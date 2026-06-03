from sqlmodel import Session
from typing import Optional
from uuid import UUID
from src.models.user import User, UserCreate
from src.auth import get_password_hash, verify_password


def create_user(session: Session, user: UserCreate) -> User:
    """
    Create a new user in the database
    Password hashing is handled here to avoid bcrypt issues
    """
    password_hash = get_password_hash(user.password)

    db_user = User(
        email=user.email,
        password_hash=password_hash,
        is_active=True
    )
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


def get_user_by_email(session: Session, email: str) -> Optional[User]:
    """
    Get a user by email
    """
    return session.query(User).filter(User.email == email).first()


def authenticate_user_service(
    session: Session,
    email: str,
    password: str
) -> Optional[User]:
    """
    Authenticate a user by email and password
    """
    user = get_user_by_email(session, email)
    if not user:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user


def get_user_by_id(session: Session, user_id: UUID) -> Optional[User]:
    """
    Get a user by ID
    """
    return session.get(User, user_id)
