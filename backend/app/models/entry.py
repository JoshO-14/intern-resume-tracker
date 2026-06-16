"""
entry.py — Defines the Entry database model.

An Entry is a single progress log within a folder — a note about what you worked
on, learned, or accomplished. Entries are the raw material that the AI later uses
to generate follow-up questions, summaries, and resume bullets.
"""

from datetime import datetime, timezone
from datetime import date as date_type  # aliased to avoid conflict with the column name below
from typing import Optional

from sqlalchemy import Integer, Text, DateTime, Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Entry(Base):
    """Represents a row in the 'entries' table."""

    __tablename__ = "entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Which folder this entry belongs to. CASCADE: deleting a folder removes all its entries.
    folder_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("folders.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # Stored directly on entries so ownership can be verified in a single query
    # without joining through the folders table.
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    content: Mapped[str] = mapped_column(Text, nullable=False)

    # Optional work date — lets users log entries for a day that already passed.
    # Distinct from created_at (when the entry was written) vs date (when the work happened).
    # Nullable so existing entries without a date still work.
    date: Mapped[Optional[date_type]] = mapped_column(Date, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
