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


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Tests for the notes MCP server."""
#
# from collections.abc import AsyncIterator
# from pathlib import Path
#
# import pytest
# from fastmcp import Client
# from fastmcp.exceptions import ToolError
#
# from notes_mcp.server import build_server
# from notes_mcp.storage import NotesStore
#
#
# # Fixture: a fresh SQLite file per test in pytest's tmp_path (never a real notes DB).
# @pytest.fixture
# def store(tmp_path: Path) -> NotesStore:
#     return NotesStore(tmp_path / "notes.db")
#
#
# # Fixture: an IN-MEMORY MCP client. Passing the server object (not a URL) to Client
# # connects without any network, so tests are fast and isolated.
# @pytest.fixture
# async def client(store: NotesStore) -> AsyncIterator[Client]:
#     async with Client(build_server(store)) as c:
#         yield c
#
#
# async def test_lists_exactly_the_four_expected_tools(client: Client) -> None:
#     tools = await client.list_tools()
#     assert {t.name for t in tools} == {"create_note", "list_notes", "search_notes", "delete_note"}
#
#
# async def test_create_then_list_returns_note(client: Client) -> None:
#     await client.call_tool("create_note", {"title": "groceries", "body": "milk"})
#     result = await client.call_tool("list_notes", {})
#     assert [n["title"] for n in result.structured_content["result"]] == ["groceries"]
#
#
# async def test_search_is_case_insensitive_and_escapes_wildcards(store: NotesStore) -> None:
#     store.create("dentist", "tuesday 9am")
#     store.create("other", "nothing")
#     assert [n.title for n in store.search("DENT")] == ["dentist"]
#     assert store.search("%") == []  # '%' is literal, not "match everything"
#
#
# async def test_delete_removes_one_note_only(client: Client, store: NotesStore) -> None:
#     a = store.create("a", "")
#     store.create("b", "")
#     await client.call_tool("delete_note", {"note_id": a.id})
#     assert [n.title for n in store.list_notes()] == ["b"]
#
#
# async def test_delete_unknown_id_returns_tool_error(client: Client) -> None:
#     with pytest.raises(ToolError, match="not found"):
#         await client.call_tool("delete_note", {"note_id": 9999})
#
#
# @pytest.mark.parametrize(
#     ("tool", "args"),
#     [
#         ("create_note", {"title": "", "body": "x"}),
#         ("create_note", {"title": "x" * 201, "body": "x"}),
#         ("list_notes", {"limit": 0}),
#     ],
# )
# async def test_input_limits_are_enforced(
#     client: Client, tool: str, args: dict[str, object]
# ) -> None:
#     with pytest.raises(ToolError):
#         await client.call_tool(tool, args)
