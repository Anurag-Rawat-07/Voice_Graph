# =====================================================================================
# mcp-servers/notes-mcp/tests/test_server.py
# PURPOSE: verify each notes tool through FastMCP's in-memory client against a temp database.
# MILESTONE: M4.
# LEARN FIRST: FastMCP in-memory testing, pytest tmp_path fixtures (ROADMAP M4).
# CONTENTS TO IMPLEMENT:
#   fixture store(tmp_path) -> NotesStore(tmp_path / "notes.db")
#   fixture client(store) -> async with fastmcp.Client(build_server(store)) as c: yield c
#   tests below; remove `pytestmark` when starting M4.
# EDGE CASES & SAFETY: never touch a real notes DB; no network.
# REFERENCES: FastMCP docs "Testing"; pytest docs "tmp_path".
# =====================================================================================
"""Tests for the notes MCP server."""

import pytest

from notes_mcp.server import build_server  # noqa: F401  (used once implemented)
from notes_mcp.storage import NotesStore  # noqa: F401  (used once implemented)

pytestmark = pytest.mark.skip(reason="TODO(M4): implement notes_mcp")


async def test_lists_exactly_the_four_expected_tools() -> None:
    """Tool names == {create_note, list_notes, search_notes, delete_note} (matches allowlist)."""


async def test_create_then_list_returns_note() -> None:
    """create_note then list_notes includes the new title."""


async def test_search_is_case_insensitive_and_escapes_wildcards() -> None:
    """'DENT' finds 'dentist'; a query of '%' does not match everything."""


async def test_delete_removes_one_note_only() -> None:
    """With two notes, delete_note(id) leaves the other one."""


async def test_delete_unknown_id_returns_tool_error() -> None:
    """delete_note(9999) -> MCP tool error mentioning 'not found'."""


async def test_input_limits_are_enforced() -> None:
    """Empty title or 201-char title -> validation error; limit=0 rejected."""
