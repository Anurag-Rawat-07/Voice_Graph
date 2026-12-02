# =====================================================================================
# backend/app/db/database.py
# PURPOSE: create the SQLModel/SQLAlchemy engine from DATABASE_URL, create tables at startup and
#   provide sessions. Sync SQLite (ADR-002) — callers run it off the event loop.
# MILESTONE: M5.
# LEARN FIRST: SQLAlchemy engine/connection pool, SQLite pragmas (WAL, foreign_keys),
#   check_same_thread, asyncio.to_thread (ROADMAP M5).
#
# CONTENTS TO IMPLEMENT:
#   def make_engine(database_url: str) -> Engine
#       create_engine(url, connect_args={"check_same_thread": False} for sqlite)
#       event listener on "connect": PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON;
#       PRAGMA busy_timeout=5000
#       ensure the parent directory of a file DB exists (mkdir parents) — never delete it.
#   def create_db_and_tables(engine: Engine) -> None   — SQLModel.metadata.create_all(engine)
#   def get_session(engine: Engine) -> Iterator[Session]  — `with Session(engine) as s: yield s`
#   For tests: make_engine("sqlite://") + StaticPool gives a shared in-memory DB.
#
# EDGE CASES & SAFETY: DATABASE_URL only from settings; no DROP/DELETE helpers here; log the DB
#   path but never credentials (for non-SQLite URLs mask the password).
# TESTS: repository tests (M5) use an in-memory engine; test_api.py overrides the session dep.
# REFERENCES: SQLModel docs "Create a Table with SQLModel - Use the Engine", "Session with
#   FastAPI Dependency"; SQLAlchemy docs "SQLite - Foreign Key Support", "Threading/Pooling".
# =====================================================================================
"""SQLite engine and session helpers."""

from __future__ import annotations

from collections.abc import Iterator

from sqlalchemy.engine import Engine
from sqlmodel import Session


def make_engine(database_url: str) -> Engine:
    """Create the engine with SQLite pragmas applied on every connection."""
    raise NotImplementedError("Milestone M5")


def create_db_and_tables(engine: Engine) -> None:
    """Create all SQLModel tables if they do not exist."""
    raise NotImplementedError("Milestone M5")


def get_session(engine: Engine) -> Iterator[Session]:
    """Yield a session and close it afterwards (FastAPI dependency style)."""
    raise NotImplementedError("Milestone M5")
