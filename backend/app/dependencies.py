"""
dependencies.py — Reusable FastAPI dependencies injected into route functions.

FastAPI's dependency injection system lets us declare shared logic (like "open a DB
session" or "get the logged-in user") in one place and reuse it across all routes
by adding it as a parameter: `current_user: User = Depends(get_current_user)`.
"""

from fastapi import Depends, HTTPException, Cookie, status
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.user import User
from app.services.auth import decode_access_token


def get_db():
    """
    Yield a database session for the duration of a single request, then close it.

    FastAPI calls this function automatically for any route that declares
    `db: Session = Depends(get_db)`. The 'yield' pattern ensures the session
    is always closed even if an error occurs mid-request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    access_token: str | None = Cookie(default=None),  # reads the httpOnly cookie automatically
    db: Session = Depends(get_db),
) -> User:
    """
    Extract and validate the current user from the JWT cookie.

    This dependency is used on any route that requires authentication.
    If the cookie is missing or the token is invalid/expired, FastAPI
    automatically returns a 401 Unauthorized response.

    Usage in a route:
        @router.get("/protected")
        def protected(current_user: User = Depends(get_current_user)):
            return {"user": current_user.email}
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not authenticated",
    )

    if not access_token:
        raise credentials_exception

    # Decode the JWT and extract the payload
    payload = decode_access_token(access_token)
    if payload is None:
        raise credentials_exception

    # 'sub' (subject) is the standard JWT claim we use to store the user's ID
    user_id: str | None = payload.get("sub")
    if user_id is None:
        raise credentials_exception

    # Look up the user in the database to ensure they still exist
    user = db.get(User, int(user_id))
    if user is None:
        raise credentials_exception

    return user
