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


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Integration tests against a running Docker MCP Gateway (opt-in: GATEWAY=1)."""
#
# import os
# from collections.abc import AsyncIterator
#
# import pytest
#
# from app.mcp.gateway_client import GatewayClient
# from tests.conftest import requires_gateway
#
# pytestmark = [pytest.mark.integration, requires_gateway]
#
#
# @pytest.fixture
# async def gateway() -> AsyncIterator[GatewayClient]:
#     client = GatewayClient(os.environ.get("MCP_GATEWAY_URL", "http://localhost:8811/mcp"))
#     await client.connect()
#     yield client
#     await client.close()
#
#
# async def test_connects_and_lists_tools(gateway: GatewayClient) -> None:
#     names = {t.name for t in await gateway.list_tools()}
#     assert "list_notes" in names
#
#
# async def test_calls_read_only_notes_tool(gateway: GatewayClient) -> None:
#     # Only read tools here: never create/delete real data from a test.
#     result = await gateway.call_tool("list_notes", {}, timeout_s=10)
#     assert result.ok
