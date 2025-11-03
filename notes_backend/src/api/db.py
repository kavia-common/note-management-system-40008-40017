"""
Database setup module for the Notes API using SQLite and SQLAlchemy.

This module exposes:
- engine: SQLAlchemy engine bound to the SQLite database
- SessionLocal: session factory for DB sessions
- Base: declarative base for models
- get_db(): FastAPI dependency for providing a session per request

The database URL defaults to a local SQLite file in the repository and can be
overridden via the DATABASE_URL environment variable (optional).
"""
from __future__ import annotations

import logging
import os
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Configure minimal logging
logger = logging.getLogger("notes_backend.db")
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setLevel(logging.INFO)
    logger.addHandler(handler)
logger.setLevel(logging.INFO)

# PUBLIC_INTERFACE
def get_database_url() -> str:
    """Return the database URL.

    Checks the DATABASE_URL environment variable; if not present, falls back to
    a local SQLite database file in the repository: ./data/notes.db
    """
    default_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "data", "notes.db")
    default_path = os.path.abspath(default_path)
    os.makedirs(os.path.dirname(default_path), exist_ok=True)
    url = os.getenv("DATABASE_URL", f"sqlite:///{default_path}")
    return url


DATABASE_URL = get_database_url()

# For SQLite, check_same_thread False for use in FastAPI/threads
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, echo=False, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


# PUBLIC_INTERFACE
def get_db() -> Generator:
    """Yield a SQLAlchemy DB session for a request lifecycle."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
