"""
schemas/user.py — Pydantic schemas for user-related request and response data.

Schemas are different from models:
  - Models (app/models/user.py) define the DATABASE table structure.
  - Schemas define the shape of data coming IN (from HTTP requests)
    and going OUT (in HTTP responses).

This separation means we can expose only the fields we want (e.g., never
return hashed_password in a response) and validate input before it touches the DB.
"""

from datetime import datetime
from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    """Data required to register a new user. EmailStr validates format automatically."""
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    """Data required to log in."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """
    What we send back to the client after register/login/me.
    Note: hashed_password is intentionally excluded — never expose it.
    """
    id: int
    email: str
    created_at: datetime

    # model_config tells Pydantic to read data from SQLAlchemy model attributes,
    # not just plain dictionaries. Required when returning ORM objects directly.
    model_config = {"from_attributes": True}
