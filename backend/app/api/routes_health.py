# =====================================================================================
# backend/app/api/routes_health.py
# PURPOSE: liveness and readiness endpoints for Docker healthchecks and the frontend status badge.
# MILESTONE: M1 (liveness); readiness details grow in M4 (gateway) and M5 (DB).
# LEARN FIRST: liveness vs readiness probes; FastAPI response models (ROADMAP M1).
#
# CONTENTS TO IMPLEMENT:
#   GET /api/health        -> HealthResponse {status: "ok", version: str}
#       Always cheap; never calls external services.
#   GET /api/health/ready  -> ReadinessResponse {status: "ready"|"degraded",
#                              checks: {database: bool, gateway: bool, tools_count: int}}
#       Returns 200 when ready, 503 when degraded. Does NOT call paid LLM/STT APIs.
#
# EDGE CASES & SAFETY: never include settings values, URLs or keys in the response.
# TESTS: test_api.py — /api/health returns 200 {"status":"ok"}; /ready returns 503 when the fake
#   gateway is disconnected.
# REFERENCES: FastAPI docs "Response Model"; Kubernetes docs "Liveness, Readiness and Startup
#   Probes" (concepts apply to Compose healthchecks).
# =====================================================================================
"""Health and readiness endpoints."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/api/health", tags=["health"])


class HealthResponse(BaseModel):
    """Liveness payload. TODO(M1): fields status: Literal["ok"], version: str."""


class ReadinessResponse(BaseModel):
    """Readiness payload. TODO(M4): fields status and checks (database, gateway, tools_count)."""


@router.get("")
async def health() -> HealthResponse:
    """Liveness probe: the process is up."""
    raise NotImplementedError("Milestone M1")


@router.get("/ready")
async def ready() -> ReadinessResponse:
    """Readiness probe: DB reachable and MCP gateway connected."""
    raise NotImplementedError("Milestone M4")


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Health and readiness endpoints (+ the allowed tool list)."""
#
# from __future__ import annotations
#
# import asyncio
# from typing import Literal
#
# from fastapi import APIRouter, Response
# from pydantic import BaseModel
# from sqlalchemy import text
#
# from app.api import Services, ServicesDep
# from app.mcp.tool_registry import ToolInfo
#
# router = APIRouter(prefix="/api/health", tags=["health"])
# tools_router = APIRouter(prefix="/api", tags=["tools"])
# VERSION = "0.1.0"
#
#
# class HealthResponse(BaseModel):
#     """Liveness payload."""
#
#     status: Literal["ok"] = "ok"
#     version: str = VERSION
#
#
# class ReadinessChecks(BaseModel):
#     """Individual readiness checks."""
#
#     database: bool
#     gateway: bool
#     tools_count: int
#
#
# class ReadinessResponse(BaseModel):
#     """Readiness payload."""
#
#     status: Literal["ready", "degraded"]
#     checks: ReadinessChecks
#
#
# # Liveness: "is the process alive?" Must be cheap and never call other services,
# # otherwise a slow dependency would make Docker restart a healthy backend.
# @router.get("")
# async def health() -> HealthResponse:
#     """Liveness probe: the process is up."""
#     return HealthResponse()
#
#
# def _db_ok(services: Services) -> bool:
#     """Run SELECT 1 against the database."""
#     try:
#         with services.engine.connect() as conn:
#             conn.execute(text("SELECT 1"))
#         return True
#     except Exception:
#         return False
#
#
# # Readiness: "can it do real work?" Checks DB + gateway. 503 tells the frontend badge
# # (and orchestrators) that the app is up but degraded. No URLs or secrets in the body.
# @router.get("/ready")
# async def ready(response: Response, services: ServicesDep) -> ReadinessResponse:
#     """Readiness probe: DB reachable and MCP gateway connected."""
#     database = await asyncio.to_thread(_db_ok, services)
#     gateway = services.gateway.connected
#     tools_count = 0
#     if gateway:
#         try:
#             tools_count = len(await services.registry.list_allowed())
#         except Exception:
#             gateway = False
#     is_ready = database and gateway
#     if not is_ready:
#         response.status_code = 503
#     return ReadinessResponse(
#         status="ready" if is_ready else "degraded",
#         checks=ReadinessChecks(database=database, gateway=gateway, tools_count=tools_count),
#     )
#
#
# @tools_router.get("/tools")
# async def list_tools(services: ServicesDep) -> list[ToolInfo]:
#     """Allowlisted tools with their risk levels (what the planner may use)."""
#     return await services.registry.list_allowed()
