# =====================================================================================
# backend/tests/integration/test_gateway.py
# PURPOSE: verify the real MCP client against a running Docker MCP Gateway (+ notes-mcp).
#   Opt-in only: `GATEWAY=1 uv run pytest -m integration`.
# MILESTONE: M4.
# LEARN FIRST: MCP sessions over streamable HTTP; gateway setup in gateway/README.md (ROADMAP M4).
# CONTENTS TO IMPLEMENT: the tests below; read MCP_GATEWAY_URL from the environment.
# EDGE CASES & SAFETY: only read-risk tools are called here (list/search notes) — never create or
#   delete in an integration test against real data.
# REFERENCES: MCP Python SDK README "Writing MCP Clients".
# =====================================================================================
"""Integration tests against a running Docker MCP Gateway."""

import pytest

from app.mcp.gateway_client import GatewayClient  # noqa: F401  (used once implemented)
from tests.conftest import requires_gateway

pytestmark = [
    pytest.mark.integration,
    requires_gateway,
    pytest.mark.skip(reason="TODO(M4): implement app.mcp.gateway_client"),
]


async def test_connects_and_lists_tools() -> None:
    """connect() then list_tools() returns at least the notes tools."""


async def test_calls_read_only_notes_tool() -> None:
    """call_tool('list_notes', {}, timeout_s=10) returns ok=True."""
