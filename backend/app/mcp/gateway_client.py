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


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Client for the Docker MCP Gateway (streamable HTTP)."""
#
# from __future__ import annotations
#
# import asyncio
# import json
# from contextlib import AsyncExitStack
# from typing import Any
#
# from mcp import Client  # high-level client of the official `mcp` SDK (v2.x)
# from pydantic import BaseModel
#
# from app.logging import get_logger
#
# log = get_logger(__name__)
# MAX_OUTPUT_CHARS = 256_000
#
#
# class GatewayToolSpec(BaseModel):
#     """Tool as reported by the gateway (not yet filtered by the allowlist)."""
#
#     name: str
#     server: str = ""  # filled by the registry if the gateway does not say which server
#     description: str = ""
#     input_schema: dict[str, Any] = {}
#
#
# class ToolCallResult(BaseModel):
#     """Result of tools/call, flattened to plain data."""
#
#     ok: bool
#     content: Any = None
#     is_error: bool = False
#
#
# class GatewayError(Exception):
#     """Connection or protocol failure talking to the gateway."""
#
#
# class GatewayTimeoutError(GatewayError):
#     """A tool call exceeded its timeout."""
#
#
# def _flatten(result: Any) -> Any:
#     """Turn an MCP CallToolResult into plain JSON-able data.
#
#     Prefer structured_content (already JSON); else join text blocks and try json.loads
#     so a tool returning a JSON string becomes a real dict/list for templating.
#     """
#     if result.structured_content is not None:
#         data = result.structured_content
#         # FastMCP wraps non-object returns as {"result": ...}
#         return data["result"] if isinstance(data, dict) and set(data) == {"result"} else data
#     text = "\n".join(getattr(block, "text", "") for block in result.content)[:MAX_OUTPUT_CHARS]
#     try:
#         return json.loads(text)
#     except ValueError:
#         return text
#
#
# class GatewayClient:
#     """Async MCP client session to the Docker MCP Gateway.
#
#     This class is deliberately "dumb": it does NOT check the allowlist. Only ToolRegistry
#     decides what may be called.
#     """
#
#     def __init__(self, url: str, connect_timeout_s: float = 10.0) -> None:
#         """Store the gateway URL (from settings)."""
#         self.url = url
#         self.connect_timeout_s = connect_timeout_s
#         self._stack: AsyncExitStack | None = None
#         self._client: Client | None = None
#
#     @property
#     def connected(self) -> bool:
#         """Whether an initialized session is open."""
#         return self._client is not None
#
#     # connect: `async with Client(url)` opens the streamable-HTTP transport and runs the
#     # MCP "initialize" handshake. We need the session to stay open for the whole app
#     # lifetime, so we enter it on an AsyncExitStack and exit it later in close().
#     async def connect(self) -> None:
#         """Open the streamable-HTTP transport and initialize the MCP session."""
#         if self.connected:
#             return
#         stack = AsyncExitStack()
#         try:
#             client = Client(self.url)
#             self._client = await asyncio.wait_for(
#                 stack.enter_async_context(client), self.connect_timeout_s
#             )
#         except Exception as exc:
#             await stack.aclose()
#             raise GatewayError(f"cannot connect to MCP gateway: {exc}") from exc
#         self._stack = stack
#         log.info("gateway_connected")
#
#     async def close(self) -> None:
#         """Close the session and transport (idempotent)."""
#         if self._stack is not None:
#             await self._stack.aclose()
#         self._stack, self._client = None, None
#
#     # _require: if the gateway was down at startup, try to connect again now. This is how
#     # the app "heals" once the gateway comes up, without a restart.
#     async def _require(self) -> Client:
#         """Return the live client, reconnecting once if needed (GatewayError if impossible)."""
#         if self._client is None:
#             await self.connect()
#         assert self._client is not None  # [noqa: S101 ](connect() either sets it or raises)
#         return self._client
#
#     # list_tools: tools/list is PAGINATED: keep asking with next_cursor until it is None.
#     async def list_tools(self) -> list[GatewayToolSpec]:
#         """Return every tool the gateway exposes (not filtered)."""
#         client, specs, cursor = await self._require(), [], None
#         while True:
#             page = await client.list_tools(cursor=cursor)
#             specs += [
#                 GatewayToolSpec(
#                     name=t.name, description=t.description or "", input_schema=t.input_schema
#                 )
#                 for t in page.tools
#             ]
#             cursor = page.next_cursor
#             if cursor is None:
#                 return specs
#
#     # call_tool: always with a timeout (asyncio.wait_for). An error REPORTED BY THE TOOL
#     # (is_error=True) is a normal result with ok=False, not an exception: the executor
#     # records it as the step's error.
#     async def call_tool(
#         self, name: str, arguments: dict[str, Any], timeout_s: float
#     ) -> ToolCallResult:
#         """Call one tool with a timeout. Callers must check the allowlist first."""
#         client = await self._require()
#         try:
#             result = await asyncio.wait_for(client.call_tool(name, arguments), timeout_s)
#         except asyncio.TimeoutError as exc:
#             raise GatewayTimeoutError(f"tool {name} timed out after {timeout_s}s") from exc
#         content = _flatten(result)
#         return ToolCallResult(ok=not result.is_error, content=content, is_error=result.is_error)
