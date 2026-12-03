# =====================================================================================
# mcp-servers/notes-mcp/src/notes_mcp/server.py
# PURPOSE: expose NotesStore as MCP tools with FastMCP: create_note (write), list_notes (read),
#   search_notes (read), delete_note (destructive). Served over streamable HTTP (or stdio) and
#   registered with the Docker MCP Gateway.
# MILESTONE: M4.
# LEARN FIRST: MCP tools (name, description, input schema from type hints), FastMCP decorators,
#   transports, tool error handling (ROADMAP M4).
#
# CONTENTS TO IMPLEMENT:
#   def build_server(store: NotesStore) -> FastMCP
#       mcp = FastMCP("notes")     # server name must match `notes` in tools_allowlist.yaml
#       @mcp.tool() create_note(title: Annotated[str, Field(min_length=1, max_length=200)],
#                               body: Annotated[str, Field(max_length=20_000)]) -> dict
#           "Create a note. Risk: write." -> note as dict
#       @mcp.tool() list_notes(limit: Annotated[int, Field(ge=1, le=100)] = 50) -> list[dict]
#           "List recent notes (id, title, created_at). Risk: read."  (omit full bodies)
#       @mcp.tool() search_notes(query: Annotated[str, Field(min_length=1, max_length=200)],
#                                limit: int = 20) -> list[dict]
#           "Search notes by text. Risk: read."
#       @mcp.tool() delete_note(note_id: int) -> dict
#           "Permanently delete ONE note by id. Risk: destructive." -> {"deleted": bool, "id"}
#           NoteNotFoundError -> raise ToolError("note <id> not found") (clear, no stack trace)
#       return mcp
#   def main() -> None
#       read env: NOTES_DB_PATH (default ./notes.db for local dev), NOTES_TRANSPORT
#       ("http" | "stdio"), NOTES_HOST, NOTES_PORT; store = NotesStore(...);
#       build_server(store).run(transport=..., host=..., port=...)
#       VERIFY the exact FastMCP run() arguments for your installed version.
#
# EDGE CASES & SAFETY: tool descriptions are read by the planner LLM — keep them factual and
#   free of instructions; outputs are plain data; validation errors return MCP tool errors (not
#   crashes); no bulk delete; never log note bodies at INFO.
# TESTS: tests/test_server.py using fastmcp.Client(build_server(store)) in memory.
# REFERENCES: FastMCP docs "Tools", "Running Your Server", "Testing" (in-memory client);
#   MCP specification "Tools".
# =====================================================================================
"""FastMCP server exposing notes tools."""

from __future__ import annotations

from fastmcp import FastMCP

from notes_mcp.storage import NotesStore


def build_server(store: NotesStore) -> FastMCP:
    """Create the FastMCP server with the four notes tools bound to `store`."""
    raise NotImplementedError("Milestone M4")


def main() -> None:
    """Console entry point: configure from env and run the server."""
    raise NotImplementedError("Milestone M4")


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """FastMCP server exposing notes tools."""
#
# from __future__ import annotations
#
# import os
# from pathlib import Path
# from typing import Annotated, Any
#
# from fastmcp import FastMCP
# from fastmcp.exceptions import ToolError
# from pydantic import Field
#
# from notes_mcp.storage import NoteNotFoundError, NotesStore
#
#
# # build_server: a FACTORY instead of a module-level `mcp = FastMCP(...)`.
# # WHY: tests can build a server around a temporary NotesStore, and importing the module
# # never opens a database (no side effects on import).
# #
# # Each @mcp.tool() function becomes an MCP tool:
# #   - the function NAME is the tool name (must match config/tools_allowlist.yaml),
# #   - the DOCSTRING becomes the description the planner LLM reads (keep it factual),
# #   - the type hints (with pydantic Field limits) become the JSON input schema, so FastMCP
# #     rejects bad input BEFORE our code runs.
# def build_server(store: NotesStore) -> FastMCP:
#     """Create the FastMCP server with the four notes tools bound to `store`."""
#     mcp = FastMCP("notes")
#
#     @mcp.tool()
#     def create_note(
#         title: Annotated[str, Field(min_length=1, max_length=200)],
#         body: Annotated[str, Field(max_length=20_000)],
#     ) -> dict[str, Any]:
#         """Create a note with a title and body. Risk: write."""
#         return store.create(title, body).model_dump(mode="json")
#
#     @mcp.tool()
#     def list_notes(limit: Annotated[int, Field(ge=1, le=100)] = 50) -> list[dict[str, Any]]:
#         """List recent notes (id, title, created_at), newest first. Risk: read."""
#         # Bodies are omitted on purpose: smaller output, less data flowing to the LLM.
#         return [
#             {"id": n.id, "title": n.title, "created_at": n.created_at.isoformat()}
#             for n in store.list_notes(limit)
#         ]
#
#     @mcp.tool()
#     def search_notes(
#         query: Annotated[str, Field(min_length=1, max_length=200)],
#         limit: Annotated[int, Field(ge=1, le=100)] = 20,
#     ) -> list[dict[str, Any]]:
#         """Search notes whose title or body contains the text (case-insensitive). Risk: read."""
#         return [n.model_dump(mode="json") for n in store.search(query, limit)]
#
#     @mcp.tool()
#     def delete_note(note_id: Annotated[int, Field(ge=1)]) -> dict[str, Any]:
#         """Permanently delete ONE note by id. Risk: destructive."""
#         try:
#             store.get(note_id)  # raises if missing -> clear error instead of {"deleted": false}
#         except NoteNotFoundError as exc:
#             # ToolError = a clean MCP tool error (is_error=True) with no stack trace.
#             raise ToolError(str(exc)) from exc
#         return {"deleted": store.delete(note_id), "id": note_id}
#
#     return mcp
#
#
# # main: the console script `notes-mcp` (see [project.scripts] in pyproject.toml).
# # All configuration comes from env vars so the same image works locally and in Docker.
# def main() -> None:
#     """Console entry point: configure from env and run the server."""
#     store = NotesStore(Path(os.getenv("NOTES_DB_PATH", "./notes.db")))
#     server = build_server(store)
#     transport = os.getenv("NOTES_TRANSPORT", "stdio")
#     if transport == "http":
#         # Streamable HTTP; the MCP endpoint is http://<host>:<port>/mcp
#         server.run(
#             transport="http",
#             host=os.getenv("NOTES_HOST", "127.0.0.1"),
#             port=int(os.getenv("NOTES_PORT", "8000")),
#         )
#     else:
#         server.run(transport="stdio")
