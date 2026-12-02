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
