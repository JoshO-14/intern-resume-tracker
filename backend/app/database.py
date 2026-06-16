"""
database.py — Sets up the SQLAlchemy database connection.

SQLAlchemy lets us interact with the database using Python objects (models)
instead of writing raw SQL. This file creates three things every other file imports:
  - engine: the actual connection to the database file/server
  - SessionLocal: a factory for creating database sessions (one per request)
  - Base: the parent class that all our database models will inherit from
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# Read the database URL from the environment variable.
# For local dev this will be a SQLite file (e.g. sqlite:///./intern_tracker.db).
# In production, swap this for a PostgreSQL URL without changing any other code.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./intern_tracker.db")

# connect_args is SQLite-specific: allows multiple threads to share one connection.
# FastAPI handles requests in multiple threads, so this is required for SQLite.
# Remove connect_args when switching to PostgreSQL — it doesn't need it.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)

# SessionLocal is not a session itself — it's a class we call to CREATE a session.
# autocommit=False means we must explicitly call session.commit() to save changes.
# autoflush=False means SQLAlchemy won't automatically push pending changes to the DB.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """
    Base class for all database models.
    Every model (User, Experience, Entry, etc.) will inherit from this.
    SQLAlchemy uses it to discover and create tables.
    """
    pass
