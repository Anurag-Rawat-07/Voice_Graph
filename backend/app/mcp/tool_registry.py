# =====================================================================================
# backend/app/mcp/tool_registry.py
# PURPOSE: the security boundary for tools. Merges the gateway's live tool list with
#   config/tools_allowlist.yaml, caches the result, and answers "may this tool be used and how
#   risky is it?". Only tools present in BOTH are visible to the planner and executor.
# MILESTONE: M4 (hardened in M8). Changes need owner approval (CLAUDE.md workflow step 2).
# LEARN FIRST: default-deny allowlists, least privilege, TTL caches, JSON Schema validation of
#   tool arguments (ROADMAP M4).
#
# CONTENTS TO IMPLEMENT:
#   class AllowlistEntry(BaseModel): server, tool, risk: RiskLevel, requires_approval: bool,
#       timeout_s: int | None, notes: str | None
#   class ToolInfo(BaseModel): server, name, description, input_schema, risk: RiskLevel,
#       requires_approval: bool (ALWAYS True for write/destructive), timeout_s
#   class ToolNotAllowedError(Exception)
#   def load_allowlist(path: Path) -> dict[tuple[str, str], AllowlistEntry]
#       parse YAML (needs a YAML parser dep -> ADR in M4); validate every entry; unknown risk ->
#       error at startup; force requires_approval=True for write/destructive.
#   class ToolRegistry:
#     __init__(gateway: GatewayClient, allowlist: dict[...], ttl_s: int)
#     async refresh() -> None       — gateway.list_tools(), keep only allowlisted, cache + ts
#     async list_allowed() -> list[ToolInfo]   — refresh if stale; used by the planner
#     get(server: str, tool: str) -> ToolInfo  — raise ToolNotAllowedError if absent
#     effective_requires_approval(step: Step) -> bool
#         = step.requires_approval OR tool.risk in {write, destructive}  (planner can only ADD
#         approval, never remove it)
#     validate_arguments(tool: ToolInfo, arguments: dict[str, Any]) -> list[str]
#         check required keys/types against input_schema (simple subset; jsonschema lib would be
#         a new dep -> ADR)
#
# EDGE CASES & SAFETY: allowlisted tool missing from the gateway -> logged warning, not offered;
#   gateway tool missing from the allowlist -> silently hidden (default deny); never trust risk
#   from planner or client; the cache must not hide a removed allowlist entry (reload on change
#   or restart).
# TESTS: tests/unit/test_tool_registry.py — unlisted tool hidden; get() of unlisted raises;
#   destructive with requires_approval:false in YAML still requires approval; stale cache
#   refreshes; invalid risk value fails loading.
# REFERENCES: MCP specification "Tools" (inputSchema); JSON Schema "Understanding JSON Schema";
#   OWASP "LLM06 Excessive Agency".
# =====================================================================================
"""Allowlist-filtered, cached tool catalog."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel

from app.mcp.gateway_client import GatewayClient
from app.workflow.models import Step


class AllowlistEntry(BaseModel):
    """One row of tools_allowlist.yaml. TODO(M4): declare fields listed in the header."""


class ToolInfo(BaseModel):
    """An allowlisted tool offered to the planner. TODO(M4): declare fields."""


class ToolNotAllowedError(Exception):
    """A step referenced a tool that is not allowlisted or not available."""


def load_allowlist(path: Path) -> dict[tuple[str, str], AllowlistEntry]:
    """Load and validate the allowlist YAML file."""
    raise NotImplementedError("Milestone M4")


class ToolRegistry:
    """Cached intersection of gateway tools and the allowlist."""

    def __init__(
        self,
        gateway: GatewayClient,
        allowlist: dict[tuple[str, str], AllowlistEntry],
        ttl_s: int,
    ) -> None:
        """Store dependencies; the cache starts empty."""
        raise NotImplementedError("Milestone M4")

    async def refresh(self) -> None:
        """Reload the tool list from the gateway and filter by the allowlist."""
        raise NotImplementedError("Milestone M4")

    async def list_allowed(self) -> list[ToolInfo]:
        """Tools the planner may use (refreshes the cache when stale)."""
        raise NotImplementedError("Milestone M4")

    def get(self, server: str, tool: str) -> ToolInfo:
        """Return an allowlisted tool or raise ToolNotAllowedError."""
        raise NotImplementedError("Milestone M4")

    def effective_requires_approval(self, step: Step) -> bool:
        """Approval is required if the planner asked for it OR the tool is write/destructive."""
        raise NotImplementedError("Milestone M4")

    def validate_arguments(self, tool: ToolInfo, arguments: dict[str, Any]) -> list[str]:
        """Return a list of problems with arguments vs the tool's input schema."""
        raise NotImplementedError("Milestone M4")
