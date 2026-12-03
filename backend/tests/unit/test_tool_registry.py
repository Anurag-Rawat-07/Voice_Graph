# =====================================================================================
# backend/tests/unit/test_tool_registry.py
# PURPOSE: the registry enforces default-deny: only allowlisted tools are visible/callable, and
#   risk levels force approval for write/destructive tools.
# MILESTONE: M4.
# LEARN FIRST: allowlists, TTL caches (ROADMAP M4).
# CONTENTS TO IMPLEMENT: the tests below with FakeGateway + a temp allowlist YAML (tmp_path).
# EDGE CASES & SAFETY: never point at the real config/tools_allowlist.yaml in unit tests except
#   one test that it loads and validates.
# REFERENCES: pytest docs "tmp_path".
# =====================================================================================
"""Tests for app.mcp.tool_registry."""

import pytest

from app.mcp.tool_registry import (  # noqa: F401  (used once implemented)
    ToolNotAllowedError,
    ToolRegistry,
    load_allowlist,
)

pytestmark = pytest.mark.skip(reason="TODO(M4): implement app.mcp.tool_registry")


async def test_gateway_tool_not_in_allowlist_is_hidden() -> None:
    """list_allowed() excludes tools the allowlist does not mention."""


async def test_get_unlisted_tool_raises() -> None:
    """get('notes', 'drop_database') raises ToolNotAllowedError."""


def test_destructive_forces_requires_approval() -> None:
    """YAML says requires_approval: false for a destructive tool -> loaded as True."""


def test_invalid_risk_value_fails_loading() -> None:
    """risk: 'maybe' -> load_allowlist raises."""


async def test_cache_refreshes_after_ttl() -> None:
    """With ttl_s=0 a second list_allowed() calls the gateway again."""


def test_repo_allowlist_file_is_valid() -> None:
    """config/tools_allowlist.yaml loads without errors."""


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Tests for app.mcp.tool_registry."""
#
# from pathlib import Path
# from typing import Any
#
# import pytest
# from pydantic import ValidationError
#
# from app.mcp.tool_registry import ToolNotAllowedError, ToolRegistry, load_allowlist
# from tests.conftest import FakeGateway, make_step
#
# REPO_ALLOWLIST = Path(__file__).parents[3] / "config" / "tools_allowlist.yaml"
#
#
# def write_yaml(tmp_path: Path, text: str) -> Path:
#     path = tmp_path / "allow.yaml"
#     path.write_text(text)
#     return path
#
#
# async def test_gateway_tool_not_in_allowlist_is_hidden(registry: ToolRegistry) -> None:
#     names = {t.name for t in await registry.list_allowed()}
#     assert "drop_database" not in names  # the gateway offers it, the allowlist does not
#     assert "list_notes" in names
#
#
# async def test_get_unlisted_tool_raises(registry: ToolRegistry) -> None:
#     with pytest.raises(ToolNotAllowedError):
#         registry.get("notes", "drop_database")
#
#
# def test_destructive_forces_requires_approval(tmp_path: Path) -> None:
#     path = write_yaml(
#         tmp_path,
#         """
# servers:
#   notes:
#     tools:
#       delete_note: {risk: destructive, requires_approval: false}
# """,
#     )
#     assert load_allowlist(path)[("notes", "delete_note")].requires_approval is True
#
#
# def test_invalid_risk_value_fails_loading(tmp_path: Path) -> None:
#     path = write_yaml(tmp_path, "servers: {notes: {tools: {x: {risk: maybe}}}}")
#     with pytest.raises(ValidationError):
#         load_allowlist(path)
#
#
# async def test_cache_refreshes_after_ttl(fake_gateway: FakeGateway, allowlist: Any) -> None:
#     reg = ToolRegistry(fake_gateway, allowlist, ttl_s=0)
#     await reg.list_allowed()
#     await reg.list_allowed()
#     assert fake_gateway.list_calls == 2
#
#
# async def test_planner_flag_cannot_remove_approval(registry: ToolRegistry) -> None:
#     step = make_step("d", tool="delete_note", requires_approval=False)
#     assert registry.effective_requires_approval(step) is True
#
#
# def test_repo_allowlist_file_is_valid() -> None:
#     assert load_allowlist(REPO_ALLOWLIST)  # loads and validates every entry
