from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import Any
from datetime import timedelta

from src.database import get_session
from src.models.user import User, UserCreate, UserRead
from src.services.auth import create_user, authenticate_user_service
from src.auth import create_access_token
from src.config import settings
from src.logging_config import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.post("/auth/register", response_model=UserRead)
def register(user: UserCreate, session: Session = Depends(get_session)) -> Any:
    logger.info(f"Registering new user with email: {user.email}")

    statement = select(User).where(User.email == user.email)
    existing_user = session.exec(statement).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    # ✅ NO password hashing here
    db_user = create_user(
        session=session,
        user=user
    )

    logger.info(f"Successfully registered user with ID: {db_user.id}")
    return db_user


@router.post("/auth/login")
def login(user: UserCreate, session: Session = Depends(get_session)) -> Any:
    logger.info(f"Login attempt for user: {user.email}")

    authenticated_user = authenticate_user_service(
        session,
        user.email,
        user.password
    )

    if not authenticated_user:
        logger.warning(f"Failed login attempt for user: {user.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(
        minutes=settings.access_token_expire_minutes
    )

    access_token = create_access_token(
        data={"sub": str(authenticated_user.id)},
        expires_delta=access_token_expires
    )

    logger.info(f"Successful login for user: {user.email}")
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.post("/auth/logout")
def logout() -> Any:
    return {"message": "Successfully logged out"}
