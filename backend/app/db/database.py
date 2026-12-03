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


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """SQLite engine and session helpers."""
#
# from __future__ import annotations
#
# from collections.abc import Iterator
# from pathlib import Path
# from typing import Any
#
# from sqlalchemy import event
# from sqlalchemy.engine import Engine
# from sqlalchemy.pool import StaticPool
# from sqlmodel import Session, SQLModel, create_engine
#
# # Importing the models registers the table classes on SQLModel.metadata,
# # which create_all() below needs.
# from app.workflow import models  # [noqa: F401]
#
#
# def _set_sqlite_pragmas(dbapi_conn: Any, _record: Any) -> None:
#     """Run on EVERY new SQLite connection.
#
#     WAL = readers don't block the writer; foreign_keys = enforce FKs (off by default in
#     SQLite!); busy_timeout = wait up to 5 s for a lock instead of failing immediately.
#     """
#     cur = dbapi_conn.cursor()
#     cur.execute("PRAGMA journal_mode=WAL")
#     cur.execute("PRAGMA foreign_keys=ON")
#     cur.execute("PRAGMA busy_timeout=5000")
#     cur.close()
#
#
# # make_engine: one Engine per process (created in the app lifespan).
# #  - "sqlite://" (no path) = in-memory DB for tests. StaticPool keeps ONE connection,
# #    otherwise every new connection would see a brand-new empty database.
# #  - check_same_thread=False: we use the engine from worker threads (asyncio.to_thread).
# def make_engine(database_url: str) -> Engine:
#     """Create the engine with SQLite pragmas applied on every connection."""
#     kwargs: dict[str, Any] = {}
#     if database_url.startswith("sqlite"):
#         kwargs["connect_args"] = {"check_same_thread": False}
#         path = database_url.split("///", 1)[1] if "///" in database_url else ""
#         if path:
#             Path(path).parent.mkdir(parents=True, exist_ok=True)  # never deletes anything
#         else:
#             kwargs["poolclass"] = StaticPool
#     engine = create_engine(database_url, **kwargs)
#     if database_url.startswith("sqlite"):
#         event.listen(engine, "connect", _set_sqlite_pragmas)
#     return engine
#
#
# def create_db_and_tables(engine: Engine) -> None:
#     """Create all SQLModel tables if they do not exist (never drops anything)."""
#     SQLModel.metadata.create_all(engine)
#
#
# # get_session: a generator = FastAPI "dependency with cleanup". Code after `yield`
# # (closing the session) runs when the request is done.
# def get_session(engine: Engine) -> Iterator[Session]:
#     """Yield a session and close it afterwards (FastAPI dependency style)."""
#     with Session(engine) as session:
#         yield session
