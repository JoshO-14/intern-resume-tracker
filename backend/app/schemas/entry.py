"""
schemas/entry.py — Pydantic schemas for entry request and response data.

Same three-schema pattern as folder.py:
  - EntryCreate: what the client sends to create an entry
  - EntryUpdate: what the client sends to edit an entry (all optional)
  - EntryResponse: what the server sends back

folder_id and user_id are NOT in EntryCreate because:
  - folder_id comes from the URL path (/api/folders/{folder_id}/entries)
  - user_id is read from the JWT cookie by the backend, never trusted from the client

The `date` field represents when the work happened, which may differ from
created_at (when the entry was written). It is optional — if omitted, the
frontend falls back to displaying created_at.
"""

from datetime import datetime
from datetime import date as date_type  # aliased to avoid shadowing the built-in
from typing import Optional

from pydantic import BaseModel


class EntryCreate(BaseModel):
    """
    Fields the client sends when creating a new entry.
    content is required; date is optional and defaults to None (no override).
    """
    content: str
    date: Optional[date_type] = None


class EntryUpdate(BaseModel):
    """
    Partial update schema — all fields optional.
    Only send the fields you want to change; omitted fields are left untouched.
    """
    content: Optional[str] = None
    date: Optional[date_type] = None


class EntryResponse(BaseModel):
    """
    Full entry data returned by the API after any create, read, or update operation.
    """
    id: int
    folder_id: int
    user_id: int
    content: str
    date: Optional[date_type]
    created_at: datetime
    updated_at: datetime

    # Required for SQLAlchemy ORM objects — see folder.py for explanation.
    model_config = {"from_attributes": True}
