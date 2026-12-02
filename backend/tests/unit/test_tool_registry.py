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
