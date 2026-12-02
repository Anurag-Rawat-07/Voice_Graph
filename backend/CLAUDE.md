# backend/CLAUDE.md — Python rules

Applies to everything under `backend/`. The root `CLAUDE.md` rules always apply too; this file
only adds to them.

## Commands (run from `backend/`)

```bash
uv sync                                   # install
uv run ruff check . --fix && uv run ruff format .
uv run mypy app
uv run pytest                             # unit tests, all providers mocked
GATEWAY=1 uv run pytest -m integration    # opt-in, needs running gateway
EVALS=1 uv run pytest -m eval             # opt-in, real LLM (free tier)
uv run uvicorn app.main:create_app --factory --reload   # from M1
```

## Rules that matter most here

- **Settings only via `app/config.py`:** get them with `get_settings()` and inject them. Never
  `os.environ[...]` elsewhere. Never put model names or URLs in code.
- **Async I/O:** routes, LLM, STT and MCP calls are `async`. Run sync SQLite work with
  `asyncio.to_thread` or a sync FastAPI dependency (ADR-002).
- **Timeouts and retries:** every httpx/OpenAI/MCP call has an explicit timeout. Retry on 429/5xx
  with exponential backoff + jitter (helper in `app/llm/client.py`).
- **Dependency injection:** services (transcriber, planner, gateway client, registry, executor,
  repositories) are created in the app lifespan and passed in through FastAPI dependencies, so
  tests can override them with fakes (`app.dependency_overrides`).
- **Logging:** use `app.logging.get_logger(__name__)` and bind `run_id`/`step_id`. Never log keys,
  full audio or full prompts at INFO level.
- **Safety:** the allowlist check (`tool_registry`) and approval gate (`approvals`) must never be
  bypassed. Transcripts and tool outputs are untrusted data. Templating never uses `eval`/`exec`
  or `str.format` on untrusted strings.
- **Size:** functions < 40 lines, full type hints, docstrings (Google style), `mypy --strict`
  clean.

## Conventions

- Layout: `api/` (HTTP only, thin) → services (`voice/`, `llm/`, `mcp/`, `workflow/`) → `db/`.
  Routes never talk to the DB or providers directly; they call services.
- Errors: each module defines its own exception (`PlannerError`, `GraphValidationError`, …). Routes
  map them to HTTP errors with a clear `detail`.
- Stubs raise `NotImplementedError("Milestone Mx")` until implemented. Keep the header comment
  block and update it when you implement or change a design.

## Test template

```python
"""Tests for app.<module> — <what behaviour>.  MILESTONE: Mx"""
import pytest

from app.<module> import <thing>


async def test_<behaviour>_<condition>(fake_gateway) -> None:
    # Arrange: build inputs with fakes from conftest.py (never real providers)
    # Act
    # Assert: one behaviour per test; assert on outputs and emitted events
    ...
```

- File per module: `tests/unit/test_<module>.py`.
- Mock HTTP with `respx`. Mock LLM/MCP with the fakes in `tests/conftest.py`.
- Use `@pytest.mark.integration` / `@pytest.mark.eval` plus a `skipif` on the env flag.
- Until a milestone is implemented, its test module carries `pytestmark = pytest.mark.skip(...)`.
  Remove that line when you start the milestone.
