"""
routers/auth.py — Authentication endpoints: register, login, logout, me.

All routes are prefixed with /api/auth (set in main.py when including this router).
"""

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.dependencies import get_db, get_current_user
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, UserResponse
from app.services.auth import create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])

# How long the cookie lasts in the browser (in seconds). Matches the JWT expiry.
COOKIE_MAX_AGE = 60 * 60  # 1 hour


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Create a new user account.

    Steps:
    1. Check the email isn't already registered.
    2. Hash the password (never store plaintext).
    3. Save the new user to the database.
    4. Return the user info (without the password).
    """
    # Check for duplicate email before attempting to insert
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists.",
        )

    new_user = User(
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)  # reload from DB so created_at and id are populated
    return new_user


@router.post("/login", response_model=UserResponse)
def login(credentials: UserLogin, response: Response, db: Session = Depends(get_db)):
    """
    Validate credentials and issue a JWT in an httpOnly cookie.

    We use an httpOnly cookie (not a response body token) so JavaScript
    cannot access the token — this protects against XSS attacks.
    The browser sends the cookie automatically on every subsequent request.
    """
    user = db.query(User).filter(User.email == credentials.email).first()

    # Use the same error message for both "user not found" and "wrong password"
    # to avoid leaking whether a given email is registered (security best practice).
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
        )

    # 'sub' (subject) stores the user's ID as a string — standard JWT convention
    token = create_access_token(data={"sub": str(user.id)})

    # Set the cookie on the response object.
    # httponly=True — JavaScript cannot read this cookie (XSS protection).
    # samesite="lax" — cookie is not sent on cross-site POST requests (CSRF protection).
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        samesite="lax",
        max_age=COOKIE_MAX_AGE,
    )
    return user


@router.post("/logout")
def logout(response: Response):
    """
    Clear the auth cookie, effectively ending the session.

    We don't need to "invalidate" the JWT on the server side — we simply
    tell the browser to delete the cookie. The old token becomes useless
    because the browser won't send it anymore.
    """
    response.delete_cookie(key="access_token")
    return {"message": "Logged out successfully."}


@router.get("/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_user)):
    """
    Return the currently authenticated user's profile.

    get_current_user (in dependencies.py) reads the cookie, verifies the JWT,
    and fetches the user from the DB — all before this function runs.
    If the user isn't authenticated, FastAPI returns 401 automatically.
    """
    return current_user
