# auth.py
from datetime import datetime, timedelta
from typing import Optional
import uuid
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from src.config import settings
from src.models.user import User
from src.database import get_session
from sqlmodel import Session
from src.logging_config import get_logger

logger = get_logger(__name__)

# ✅ Safe bcrypt context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

security = HTTPBearer()


# ------------------ PASSWORD FUNCTIONS ------------------
def get_password_hash(password: str) -> str:
    """
    Hash password safely, truncate to 72 chars to satisfy bcrypt limitation.
    """
    safe_password = password[:72]  # bcrypt max 72 bytes
    try:
        return pwd_context.hash(safe_password)
    except Exception as e:
        logger.error(f"Error hashing password: {e}")
        raise


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify password safely with bcrypt.
    """
    safe_password = plain_password[:72]  # truncate same way
    try:
        return pwd_context.verify(safe_password, hashed_password)
    except Exception as e:
        logger.error(f"Error verifying password: {e}")
        raise


# ------------------ JWT TOKEN FUNCTIONS ------------------
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(credentials.credentials, settings.secret_key, algorithms=[settings.algorithm])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = session.get(User, uuid.UUID(user_id))
    if user is None:
        raise credentials_exception
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Inactive user",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


# ------------------ AUTHENTICATION ------------------
def verify_token(token: str) -> dict:
    """
    Verify and decode a JWT token.

    Args:
        token: JWT token to verify

    Returns:
        dict: Decoded token payload

    Raises:
        JWTError: If the token is invalid
    """
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except JWTError:
        raise


def authenticate_user(session: Session, email: str, password: str) -> Optional[User]:
    from .services.auth import get_user_by_email
    user = get_user_by_email(session, email)
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user
