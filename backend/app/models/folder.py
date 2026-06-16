"""
folder.py — Defines the Folder database model.

A Folder is the primary organizational unit in this app. It represents a single
experience: an internship, technical project, research project, extracurricular
activity, or anything else worth documenting. Each folder belongs to one user and
holds multiple progress entries.
"""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Folder(Base):
    """Represents a row in the 'folders' table."""

    __tablename__ = "folders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Every folder belongs to exactly one user. ondelete="CASCADE" means if the
    # user account is deleted, all their folders are deleted automatically.
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)

    # Optional free-text description — useful for providing context about the experience.
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )

    # onupdate fires automatically whenever SQLAlchemy issues an UPDATE on this row,
    # so updated_at always reflects the last time the folder was changed.
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
