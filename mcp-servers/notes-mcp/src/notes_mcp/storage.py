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


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """SQLite-backed notes storage."""
#
# from __future__ import annotations
#
# # WHY sqlite3 from the standard library? notes-mcp is tiny: one table, one process.
# # No ORM is needed, and `?` placeholders give us safe, parameterised SQL for free.
# import sqlite3
# import threading
# from datetime import datetime, timezone
# from pathlib import Path
#
# from pydantic import BaseModel
#
# MAX_TITLE = 200
# MAX_BODY = 20_000
#
# SCHEMA = """
# CREATE TABLE IF NOT EXISTS notes (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     title TEXT NOT NULL,
#     body TEXT NOT NULL,
#     created_at TEXT NOT NULL,
#     updated_at TEXT NOT NULL
# )
# """
#
#
# class Note(BaseModel):
#     """A stored note (what tools return, as a dict via model_dump)."""
#
#     id: int
#     title: str
#     body: str
#     created_at: datetime
#     updated_at: datetime
#
#
# class NoteNotFoundError(Exception):
#     """No note with that id."""
#
#
# def _now() -> str:
#     """Current UTC time as ISO-8601 text (SQLite has no real datetime type)."""
#     return datetime.now(timezone.utc).isoformat()
#
#
# def _escape_like(text: str) -> str:
#     """Escape LIKE wildcards so a user query of '%' matches a literal percent sign.
#
#     WHY: in SQL LIKE, '%' means "anything" and '_' means "any one char". Without escaping,
#     searching for '%' would return every note.
#     """
#     return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
#
#
# def _row_to_note(row: sqlite3.Row) -> Note:
#     """Convert one database row into a Note model."""
#     return Note(
#         id=row["id"],
#         title=row["title"],
#         body=row["body"],
#         created_at=datetime.fromisoformat(row["created_at"]),
#         updated_at=datetime.fromisoformat(row["updated_at"]),
#     )
#
#
# class NotesStore:
#     """CRUD + search over a SQLite notes table."""
#
#     # __init__: create the folder, open ONE connection, create the table.
#     # check_same_thread=False lets FastMCP call us from worker threads; the Lock makes
#     # sure only one thread uses the connection at a time.
#     def __init__(self, db_path: Path) -> None:
#         """Open (or create) the database at db_path."""
#         db_path.parent.mkdir(parents=True, exist_ok=True)
#         self._conn = sqlite3.connect(db_path, check_same_thread=False)
#         self._conn.row_factory = sqlite3.Row  # rows behave like dicts: row["title"]
#         self._lock = threading.Lock()
#         with self._lock, self._conn:  # `with conn` = commit on success, rollback on error
#             self._conn.execute("PRAGMA journal_mode=WAL")
#             self._conn.execute(SCHEMA)
#
#     # create: validate again here (defence in depth: the tool layer validates too),
#     # insert, then read the row back so the caller gets the real id + timestamps.
#     def create(self, title: str, body: str) -> Note:
#         """Insert a note and return it."""
#         title = title.strip()
#         if not title or len(title) > MAX_TITLE:
#             raise ValueError(f"title must be 1..{MAX_TITLE} characters")
#         if len(body) > MAX_BODY:
#             raise ValueError(f"body must be at most {MAX_BODY} characters")
#         now = _now()
#         with self._lock, self._conn:
#             cur = self._conn.execute(
#                 "INSERT INTO notes (title, body, created_at, updated_at) VALUES (?, ?, ?, ?)",
#                 (title, body, now, now),
#             )
#             note_id = cur.lastrowid
#         assert note_id is not None  # [noqa: S101 ](sqlite always sets lastrowid after INSERT)
#         return self.get(note_id)
#
#     # list_notes: newest first. `id DESC` breaks ties when two notes share a timestamp.
#     def list_notes(self, limit: int = 50) -> list[Note]:
#         """Newest notes first."""
#         with self._lock:
#             rows = self._conn.execute(
#                 "SELECT * FROM notes ORDER BY created_at DESC, id DESC LIMIT ?", (limit,)
#             ).fetchall()
#         return [_row_to_note(r) for r in rows]
#
#     # search: LIKE is case-insensitive for ASCII in SQLite. ESCAPE '\' tells SQLite which
#     # character we used in _escape_like.
#     def search(self, query: str, limit: int = 20) -> list[Note]:
#         """Case-insensitive substring search in title and body."""
#         pattern = f"%{_escape_like(query)}%"
#         with self._lock:
#             rows = self._conn.execute(
#                 "SELECT * FROM notes WHERE title LIKE ? ESCAPE '\\' OR body LIKE ? ESCAPE '\\' "
#                 "ORDER BY created_at DESC, id DESC LIMIT ?",
#                 (pattern, pattern, limit),
#             ).fetchall()
#         return [_row_to_note(r) for r in rows]
#
#     def get(self, note_id: int) -> Note:
#         """Return one note or raise NoteNotFoundError."""
#         with self._lock:
#             row = self._conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
#         if row is None:
#             raise NoteNotFoundError(f"note {note_id} not found")
#         return _row_to_note(row)
#
#     # delete: exactly ONE row by primary key. There is deliberately no "delete all".
#     def delete(self, note_id: int) -> bool:
#         """Delete one note by id; True if something was deleted."""
#         with self._lock, self._conn:
#             cur = self._conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
#         return cur.rowcount > 0
#
#     def close(self) -> None:
#         """Close the connection."""
#         self._conn.close()
