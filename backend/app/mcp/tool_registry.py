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


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Allowlist-filtered, cached tool catalog."""
#
# from __future__ import annotations
#
# import time
# from pathlib import Path
# from typing import Any, Protocol
#
# # PyYAML: needs an ADR + `uv add pyyaml` (and types-PyYAML for mypy) before you use it.
# import yaml  # type: ignore[import-untyped]
# from pydantic import BaseModel, model_validator
#
# from app.logging import get_logger
# from app.mcp.gateway_client import GatewayToolSpec
# from app.workflow.models import RiskLevel, Step
#
# log = get_logger(__name__)
#
#
# class AllowlistEntry(BaseModel):
#     """One row of tools_allowlist.yaml."""
#
#     server: str
#     tool: str
#     risk: RiskLevel  # an unknown value like "maybe" fails validation at startup
#     requires_approval: bool = False
#     timeout_s: int | None = None
#     notes: str | None = None
#
#     # Safety rule enforced at LOAD time: write/destructive ALWAYS need approval, even if
#     # someone wrote `requires_approval: false` in the YAML.
#     @model_validator(mode="after")
#     def force_approval(self) -> AllowlistEntry:
#         """write/destructive -> requires_approval=True."""
#         if self.risk != RiskLevel.read:
#             self.requires_approval = True
#         return self
#
#
# class ToolInfo(BaseModel):
#     """An allowlisted tool offered to the planner."""
#
#     server: str
#     name: str
#     description: str = ""
#     input_schema: dict[str, Any] = {}
#     risk: RiskLevel
#     requires_approval: bool
#     timeout_s: int | None = None
#
#
# class ToolNotAllowedError(Exception):
#     """A step referenced a tool that is not allowlisted or not available."""
#
#
# class ToolLister(Protocol):
#     """What the registry needs from a gateway (GatewayClient or a test fake)."""
#
#     async def list_tools(self) -> list[GatewayToolSpec]:
#         """Return every tool the gateway exposes."""
#         ...
#
#
# # load_allowlist: YAML shape is servers -> <server> -> tools -> <tool> -> {risk, ...}.
# # We flatten it into a dict keyed by (server, tool) for O(1) lookups.
# def load_allowlist(path: Path) -> dict[tuple[str, str], AllowlistEntry]:
#     """Load and validate the allowlist YAML file."""
#     data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
#     entries: dict[tuple[str, str], AllowlistEntry] = {}
#     for server, server_cfg in (data.get("servers") or {}).items():
#         for tool, cfg in ((server_cfg or {}).get("tools") or {}).items():
#             entries[(server, tool)] = AllowlistEntry(server=server, tool=tool, **(cfg or {}))
#     return entries
#
#
# # check_arguments: a SMALL subset of JSON Schema (required keys + basic types).
# # A full validator (the `jsonschema` package) would be a new dependency -> ADR first.
# # Module-level so the debugger can reuse it for suggested arguments.
# def check_arguments(input_schema: dict[str, Any], arguments: dict[str, Any]) -> list[str]:
#     """Return problems with arguments vs an input schema (empty list = OK)."""
#     props: dict[str, Any] = input_schema.get("properties", {})
#     problems = [
#         f"missing required argument '{k}'"
#         for k in input_schema.get("required", [])
#         if k not in arguments
#     ]
#     types: dict[str, type | tuple[type, ...]] = {
#         "string": str,
#         "integer": int,
#         "number": (int, float),
#         "boolean": bool,
#         "array": list,
#         "object": dict,
#     }
#     for key, value in arguments.items():
#         expected = props.get(key, {}).get("type")
#         if expected in types and not isinstance(value, types[expected]):
#             problems.append(f"argument '{key}' should be {expected}")
#     return problems
#
#
# class ToolRegistry:
#     """Cached intersection of gateway tools and the allowlist (default deny)."""
#
#     def __init__(
#         self,
#         gateway: ToolLister,
#         allowlist: dict[tuple[str, str], AllowlistEntry],
#         ttl_s: int,
#     ) -> None:
#         """Store dependencies; the cache starts empty."""
#         self.gateway = gateway
#         self.allowlist = allowlist
#         self.ttl_s = ttl_s
#         self._tools: dict[tuple[str, str], ToolInfo] = {}
#         self._loaded_at: float | None = None
#
#     def _match_entry(self, spec: GatewayToolSpec) -> AllowlistEntry | None:
#         """Find the allowlist entry for a gateway tool.
#
#         The gateway may or may not tell us the server name; when it does not, we match on
#         the tool name alone. VERIFY how your gateway names tools (gateway/README.md).
#         """
#         if spec.server:
#             return self.allowlist.get((spec.server, spec.name))
#         return next((e for (_, t), e in self.allowlist.items() if t == spec.name), None)
#
#     # refresh: ask the gateway what exists, keep only what the allowlist names.
#     # Gateway tool NOT in the allowlist -> silently hidden (default deny).
#     async def refresh(self) -> None:
#         """Reload the tool list from the gateway and filter by the allowlist."""
#         tools: dict[tuple[str, str], ToolInfo] = {}
#         for spec in await self.gateway.list_tools():
#             entry = self._match_entry(spec)
#             if entry is None:
#                 continue
#             tools[(entry.server, entry.tool)] = ToolInfo(
#                 server=entry.server,
#                 name=entry.tool,
#                 description=spec.description,
#                 input_schema=spec.input_schema,
#                 risk=entry.risk,
#                 requires_approval=entry.requires_approval,
#                 timeout_s=entry.timeout_s,
#             )
#         missing = set(self.allowlist) - set(tools)
#         if missing:
#             log.warning("allowlisted_tools_missing", tools=sorted(f"{s}/{t}" for s, t in missing))
#         self._tools, self._loaded_at = tools, time.monotonic()
#
#     async def list_allowed(self) -> list[ToolInfo]:
#         """Tools the planner may use (refreshes the cache when stale)."""
#         stale = self._loaded_at is None or time.monotonic() - self._loaded_at >= self.ttl_s
#         if stale:
#             await self.refresh()
#         return list(self._tools.values())
#
#     def get(self, server: str, tool: str) -> ToolInfo:
#         """Return an allowlisted tool or raise ToolNotAllowedError."""
#         info = self._tools.get((server, tool))
#         if info is None:
#             raise ToolNotAllowedError(f"tool {server}/{tool} is not allowed")
#         return info
#
#     # effective_requires_approval: the planner can ADD approval but never REMOVE it.
#     def effective_requires_approval(self, step: Step) -> bool:
#         """Approval is required if the planner asked for it OR the tool is write/destructive."""
#         tool = self.get(step.server, step.tool)
#         return step.requires_approval or tool.requires_approval or tool.risk != RiskLevel.read
#
#     def validate_arguments(self, tool: ToolInfo, arguments: dict[str, Any]) -> list[str]:
#         """Return a list of problems with arguments vs the tool's input schema."""
#         return check_arguments(tool.input_schema, arguments)
