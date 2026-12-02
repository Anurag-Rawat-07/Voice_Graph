# =====================================================================================
# mcp-servers/notes-mcp/src/notes_mcp/storage.py
# PURPOSE: SQLite persistence for notes, with no MCP code, so it is easy to unit test.
# MILESTONE: M4.
# LEARN FIRST: stdlib sqlite3, parameterised queries, FTS vs LIKE search, context managers
#   (ROADMAP M4).
#
# CONTENTS TO IMPLEMENT:
#   class Note(BaseModel): id: int; title: str; body: str; created_at: datetime (UTC);
#       updated_at: datetime
#   class NoteNotFoundError(Exception)
#   class NotesStore:
#     __init__(db_path: Path)          — mkdir parent; connect lazily; create table:
#         notes(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, body TEXT NOT NULL,
#               created_at TEXT NOT NULL, updated_at TEXT NOT NULL)
#         PRAGMA journal_mode=WAL
#     create(title: str, body: str) -> Note
#     list(limit: int = 50) -> list[Note]          (newest first)   [name it list_notes]
#     search(query: str, limit: int = 20) -> list[Note]
#         LIKE '%' || ? || '%' on title/body with ESCAPE for % and _ in the user query
#         (optional upgrade: SQLite FTS5)
#     get(note_id: int) -> Note                     (NoteNotFoundError)
#     delete(note_id: int) -> bool                  (True if a row was deleted)
#     close() -> None
#
# EDGE CASES & SAFETY: ONLY `?` placeholders; enforce length limits again here (defence in
#   depth); concurrent access from one process — one connection with check_same_thread=False
#   and a lock, or a connection per call; never delete the DB file.
# TESTS: tests/test_server.py covers storage through the tools; add storage-only tests if useful.
# REFERENCES: Python docs "sqlite3 — DB-API 2.0 interface for SQLite databases" (placeholders,
#   context managers); SQLite docs "The LIKE operator", "FTS5".
# =====================================================================================
"""SQLite-backed notes storage."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel


class Note(BaseModel):
    """A stored note. TODO(M4): id, title, body, created_at, updated_at."""


class NoteNotFoundError(Exception):
    """No note with that id."""


class NotesStore:
    """CRUD + search over a SQLite notes table."""

    def __init__(self, db_path: Path) -> None:
        """Open (or create) the database at db_path."""
        raise NotImplementedError("Milestone M4")

    def create(self, title: str, body: str) -> Note:
        """Insert a note and return it."""
        raise NotImplementedError("Milestone M4")

    def list_notes(self, limit: int = 50) -> list[Note]:
        """Newest notes first."""
        raise NotImplementedError("Milestone M4")

    def search(self, query: str, limit: int = 20) -> list[Note]:
        """Case-insensitive substring search in title and body."""
        raise NotImplementedError("Milestone M4")

    def get(self, note_id: int) -> Note:
        """Return one note or raise NoteNotFoundError."""
        raise NotImplementedError("Milestone M4")

    def delete(self, note_id: int) -> bool:
        """Delete one note by id; True if something was deleted."""
        raise NotImplementedError("Milestone M4")

    def close(self) -> None:
        """Close the connection."""
        raise NotImplementedError("Milestone M4")
