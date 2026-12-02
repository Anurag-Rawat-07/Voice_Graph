# =====================================================================================
# PURPOSE: MCP client side: connection to the Docker MCP Gateway (gateway_client) and the cached,
#   allowlist-filtered tool catalog (tool_registry).
# MILESTONE: M4.
# LEARN FIRST: MCP architecture (host/client/server), transports (ROADMAP M4).
# NOTE: this package is `app.mcp`; the official SDK is the top-level `mcp` package. Always use
#   absolute imports (`from mcp import ClientSession`) so the two never get confused.
# CONTENTS TO IMPLEMENT: nothing here.
# EDGE CASES & SAFETY: only tool_registry decides what is callable; gateway_client is "dumb".
# TESTS: tests/unit/test_tool_registry.py, tests/integration/test_gateway.py.
# REFERENCES: Model Context Protocol specification; MCP Python SDK README.
# =====================================================================================
"""MCP gateway client and tool registry."""
