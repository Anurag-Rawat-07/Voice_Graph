# mcp-servers/notes-mcp/CLAUDE.md — rules for our MCP server

Applies to everything under `mcp-servers/notes-mcp/`. The root `CLAUDE.md` rules always apply;
this file only adds to them.

## What this is

A tiny MCP server built with FastMCP, exposing SQLite-backed notes as tools: `create_note`,
`list_notes`, `search_notes` and `delete_note`. It runs as its own container and is reached
**only through the Docker MCP Gateway** (see `gateway/README.md`). The backend never talks to it
directly.

## Commands (run from `mcp-servers/notes-mcp/`)

```bash
uv sync
uv run ruff check . && uv run ruff format --check .
uv run mypy src
uv run pytest
uv run notes-mcp            # from M4: start the server (transport chosen by env, see server.py)
```

## Rules that matter most here

- **Every tool declares its risk** in its docstring, and that risk must match
  `config/tools_allowlist.yaml` (`list_notes` and `search_notes` are read, `create_note` is
  write, `delete_note` is destructive). If you add or rename a tool, update the allowlist after
  asking the owner. Tools that are not allowlisted are invisible to the app.
- **Validate every input** with type hints / pydantic `Field` constraints: max title 200 chars,
  max body 20,000 chars, max query 200 chars, `limit` between 1 and 100.
- **Parameterised SQL only** (`?` placeholders). Never build SQL with f-strings.
- **Tool output is data:** return plain structured data (dicts/lists). Never return text that
  looks like instructions to the model.
- **No network access, no filesystem access** outside `NOTES_DB_PATH`.
- **Deletes are explicit:** `delete_note` deletes exactly one note by id. Never delete "by query"
  or in bulk.
- Keep the server stateless apart from the DB, so restarting the container is safe.

## Conventions

- `storage.py` is pure persistence (sync sqlite3) and has no MCP imports. `server.py` holds the
  thin tool wrappers and calls storage.
- Configuration comes from env vars only: `NOTES_DB_PATH`, `NOTES_TRANSPORT`, `NOTES_HOST`,
  `NOTES_PORT`.
- Tests use FastMCP's in-memory client (`Client(mcp)`) and a `tmp_path` database. They never use
  the network.

## Tool template

```python
@mcp.tool()
def create_note(title: str, body: str) -> dict[str, Any]:
    """Create a note and return it.

    Risk: write (requires approval in VoiceGraph).
    """
    ...
```

## Test template

```python
async def test_<tool>_<behaviour>(client) -> None:
    result = await client.call_tool("<tool>", {...})
    assert ...
```
