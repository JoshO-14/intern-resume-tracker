"""
user.py — Defines the User database model.

A SQLAlchemy model is a Python class that maps to a database table.
Each class attribute with a Column() becomes a column in that table.
"""

from datetime import datetime, timezone
from sqlalchemy import Integer, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class User(Base):
    """Represents a row in the 'users' table."""

    __tablename__ = "users"

    # Integer primary key that auto-increments — SQLite and PostgreSQL both support this.
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # unique=True enforces that no two users can share an email at the database level.
    # index=True speeds up lookups by email (login queries).
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)

    # We NEVER store the raw password — only the bcrypt hash.
    # Even if the database is leaked, hashed passwords are not reversible.
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)

    # Automatically records when the account was created.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )
