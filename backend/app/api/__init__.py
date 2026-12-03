# =====================================================================================
# PURPOSE: HTTP + WebSocket layer. Routes here are THIN: parse/validate input, call a service,
#   map service errors to HTTP errors. No business logic, no direct DB or provider calls.
# MILESTONE: M1 (health) and M2-M8 (one router per feature).
# LEARN FIRST: FastAPI APIRouter, Depends, response_model (ROADMAP M1).
# CONTENTS TO IMPLEMENT: optionally a `deps.py`-style set of dependency getters here
#   (get_planner, get_executor, get_repo, ...) reading services from request.app.state.
# EDGE CASES & SAFETY: every route validates sizes/limits from Settings before calling services.
# TESTS: tests/integration/test_api.py.
# REFERENCES: FastAPI docs "Bigger Applications - Multiple Files", "Dependencies".
# =====================================================================================
"""HTTP and WebSocket routers."""

# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """HTTP and WebSocket routers + the shared `Services` dependency."""
#
# from __future__ import annotations
#
# from dataclasses import dataclass
# from typing import Annotated
#
# from fastapi import Depends, Request
# from sqlalchemy.engine import Engine
#
# from app.config import Settings
# from app.db.repositories import RunRepository, WorkflowRepository
# from app.llm.debugger import Debugger
# from app.llm.planner import Planner
# from app.mcp.gateway_client import GatewayClient
# from app.mcp.tool_registry import ToolRegistry
# from app.voice.transcriber import Transcriber
# from app.workflow.approvals import ApprovalGate
# from app.workflow.events import EventBus
# from app.workflow.executor import Executor
# from app.workflow.scheduler import WorkflowScheduler
#
#
# # Services: every long-lived object the routes need, created ONCE in the app lifespan
# # (app/main.py) and stored on app.state.services.
# # WHY one container? Tests build a Services object full of fakes and pass it to
# # create_app(settings, services=...): one injection point, no global variables.
# @dataclass
# class Services:
#     """Everything the routes depend on."""
#
#     settings: Settings
#     engine: Engine
#     transcriber: Transcriber
#     planner: Planner
#     debugger: Debugger
#     gateway: GatewayClient
#     registry: ToolRegistry
#     workflows: WorkflowRepository
#     runs: RunRepository
#     events: EventBus
#     approvals: ApprovalGate
#     executor: Executor
#     scheduler: WorkflowScheduler | None = None
#
#
# # get_services: a FastAPI dependency (see ServicesDep below).
# # Request gives access to the app (and therefore app.state).
# def get_services(request: Request) -> Services:
#     """Return the Services created in the lifespan."""
#     services: Services = request.app.state.services
#     return services
#
#
# # ServicesDep: write `services: ServicesDep` in a route signature instead of repeating
# # `services: Services = Depends(get_services)` everywhere (Annotated dependency style).
# ServicesDep = Annotated[Services, Depends(get_services)]
