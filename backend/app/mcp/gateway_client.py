# =====================================================================================
# backend/app/mcp/gateway_client.py
# PURPOSE: a thin async wrapper around the official MCP Python SDK client that connects to the
#   Docker MCP Gateway over streamable HTTP, lists tools and calls tools with timeouts.
# MILESTONE: M4.
# LEARN FIRST: MCP sessions (initialize, tools/list, tools/call), streamable HTTP transport,
#   async context managers and AsyncExitStack, reconnect with backoff (ROADMAP M4).
#
# CONTENTS TO IMPLEMENT:
#   class GatewayToolSpec(BaseModel): name, server (if the gateway prefixes/annotates it),
#       description, input_schema: dict[str, Any]
#   class ToolCallResult(BaseModel): ok: bool; content: Any (text/json parts flattened);
#       is_error: bool; raw: dict[str, Any] | None
#   class GatewayError(Exception) / GatewayTimeoutError(GatewayError)
#   class GatewayClient:
#     __init__(url: str, connect_timeout_s: float = 10)
#     async connect() -> None
#         AsyncExitStack: enter `streamablehttp_client(url)` (from mcp.client.streamable_http)
#         -> (read, write, _); enter `ClientSession(read, write)`; await session.initialize().
#         Retry with backoff; set self.connected.
#     async close() -> None              — aclose the exit stack; idempotent
#     @property connected -> bool
#     async list_tools() -> list[GatewayToolSpec]    — session.list_tools(), handle pagination
#     async call_tool(name: str, arguments: dict[str, Any], timeout_s: float) -> ToolCallResult
#         asyncio.wait_for(session.call_tool(name, arguments), timeout_s); map isError results
#         to ToolCallResult(ok=False); on connection loss reconnect once then retry ONLY for
#         read-risk tools (the caller decides via a flag) — never blindly retry writes.
#
# EDGE CASES & SAFETY: this class does NOT check the allowlist — callers must go through
#   ToolRegistry. Tool outputs are untrusted: returned as data, never interpreted. Cap output
#   size (e.g. 256 KB) and mark truncation. Verify how the gateway names tools from multiple
#   servers (prefixes?) and record it in gateway/README.md.
# TESTS: tests/integration/test_gateway.py (GATEWAY=1): connects, lists >0 tools, calls
#   notes list_notes. Unit tests use a FakeGateway from conftest instead of this class.
# REFERENCES: MCP Python SDK README ("Writing MCP Clients", "Streamable HTTP Transport");
#   MCP specification "Transports", "Tools"; Docker docs "MCP Gateway".
# =====================================================================================
"""Client for the Docker MCP Gateway (streamable HTTP)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class GatewayToolSpec(BaseModel):
    """Tool as reported by the gateway. TODO(M4): name, server, description, input_schema."""


class ToolCallResult(BaseModel):
    """Result of tools/call. TODO(M4): ok, content, is_error, raw."""


class GatewayError(Exception):
    """Connection or protocol failure talking to the gateway."""


class GatewayTimeoutError(GatewayError):
    """A tool call exceeded its timeout."""


class GatewayClient:
    """Async MCP client session to the Docker MCP Gateway."""

    def __init__(self, url: str, connect_timeout_s: float = 10.0) -> None:
        """Store the gateway URL (from settings)."""
        raise NotImplementedError("Milestone M4")

    @property
    def connected(self) -> bool:
        """Whether an initialized session is open."""
        raise NotImplementedError("Milestone M4")

    async def connect(self) -> None:
        """Open the streamable-HTTP transport and initialize the MCP session."""
        raise NotImplementedError("Milestone M4")

    async def close(self) -> None:
        """Close the session and transport (idempotent)."""
        raise NotImplementedError("Milestone M4")

    async def list_tools(self) -> list[GatewayToolSpec]:
        """Return every tool the gateway exposes (not filtered)."""
        raise NotImplementedError("Milestone M4")

    async def call_tool(
        self, name: str, arguments: dict[str, Any], timeout_s: float
    ) -> ToolCallResult:
        """Call one tool with a timeout. Callers must check the allowlist first."""
        raise NotImplementedError("Milestone M4")
