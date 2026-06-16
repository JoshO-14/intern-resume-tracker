"""
schemas/folder.py — Pydantic schemas for folder request and response data.

Why separate schemas instead of one class?
  Each schema represents data at a different stage of its lifecycle:
  - FolderCreate: what the client sends IN to create a folder (required fields only)
  - FolderUpdate: what the client sends IN to edit a folder (all fields optional)
  - FolderResponse: what the server sends OUT (includes id, timestamps, user_id)

  This separation prevents exposing internal fields by accident and lets us
  enforce different validation rules depending on the operation.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class FolderCreate(BaseModel):
    """
    Fields required to create a new folder.

    Only title is required — description is optional context the user can add later.
    user_id is NOT here because we never trust the client to say who they are;
    the backend reads the authenticated user from the JWT cookie instead.
    """
    title: str
    description: Optional[str] = None


class FolderUpdate(BaseModel):
    """
    Fields the client can change on an existing folder.

    All fields are Optional because this is used for PATCH (partial update),
    not PUT (full replacement). If title is None, the backend leaves it unchanged.
    This lets the client send only the field they want to update.
    """
    title: Optional[str] = None
    description: Optional[str] = None


class FolderResponse(BaseModel):
    """
    What the API returns after any folder operation (create, read, update).

    Includes all fields the frontend needs: id (to reference this folder in future
    requests), user_id, title, description, and timestamps.
    """
    id: int
    user_id: int
    title: str
    description: Optional[str]
    created_at: datetime
    updated_at: datetime

    # from_attributes=True tells Pydantic to read data from SQLAlchemy ORM objects.
    # Without this, Pydantic would expect a plain dictionary and fail when given
    # a Folder model instance returned by the database query.
    model_config = {"from_attributes": True}
