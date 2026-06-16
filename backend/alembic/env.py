"""
alembic/env.py — Alembic runtime configuration.

Alembic runs this file whenever you run migration commands (alembic upgrade head,
alembic revision --autogenerate, etc.). We customize it to:
  1. Read DATABASE_URL from our .env file instead of alembic.ini
  2. Point Alembic at our SQLAlchemy models so it can detect schema changes
"""

import os
from logging.config import fileConfig
from dotenv import load_dotenv
from sqlalchemy import engine_from_config, pool
from alembic import context

# Load .env so DATABASE_URL is available
load_dotenv()

# Alembic's config object — reads from alembic.ini
config = context.config

# Set up Python logging using alembic.ini settings
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Override the database URL from the environment variable.
# This means you never hardcode your database URL in alembic.ini.
config.set_main_option("sqlalchemy.url", os.getenv("DATABASE_URL", "sqlite:///./intern_tracker.db"))

# Import Base and all models so Alembic knows what tables should exist.
# 'autogenerate' compares these models against the current DB and writes migration scripts.
import app.models  # noqa: F401 — triggers model imports in app/models/__init__.py
from app.database import Base

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """
    Run migrations without a live database connection.
    Useful for generating SQL scripts to review before applying.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """
    Run migrations with a live database connection.
    This is the normal mode when you run `alembic upgrade head`.
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
