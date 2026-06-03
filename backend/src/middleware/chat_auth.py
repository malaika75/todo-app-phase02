"""Authentication middleware for chat endpoints in the Todo AI Chatbot Phase III"""

from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from jose import JWTError, jwt
from src.config import settings
from src.auth import verify_token


security = HTTPBearer()


def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """
    Extract and verify the user ID from the JWT token in the Authorization header.

    Args:
        credentials: The HTTP authorization credentials from the header

    Returns:
        str: The user ID extracted from the token

    Raises:
        HTTPException: If the token is invalid or missing
    """
    try:
        token = credentials.credentials
        payload = verify_token(token)
        user_id = payload.get("user_id") or payload.get("sub")

        if user_id is None:
            raise HTTPException(status_code=401, detail="Could not validate credentials")

        return str(user_id)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except JWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")


def require_authenticated_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Middleware to require an authenticated user for chat endpoints.

    This function verifies that the user is authenticated by checking the JWT token,
    but doesn't return the user ID. Use this for endpoints that need authentication
    but don't necessarily need the user ID.

    Args:
        credentials: The HTTP authorization credentials from the header

    Raises:
        HTTPException: If the token is invalid or missing
    """
    try:
        token = credentials.credentials
        payload = verify_token(token)
        user_id = payload.get("user_id") or payload.get("sub")

        if user_id is None:
            raise HTTPException(status_code=401, detail="Could not validate credentials")

    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except JWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")