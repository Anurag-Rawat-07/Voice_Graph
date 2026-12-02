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
