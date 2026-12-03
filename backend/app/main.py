# =====================================================================================
# backend/app/main.py
# PURPOSE: FastAPI application factory. Wires settings, logging, CORS, routers and the lifespan
#   that creates long-lived services (MCP gateway client, tool registry, DB engine, event bus,
#   executor, scheduler) and stores them on app.state for dependency injection.
# MILESTONE: M1 (factory, CORS, health router); grows in M2-M8 as services are added.
# LEARN FIRST: FastAPI "Lifespan Events", APIRouter, dependency injection and
#   dependency_overrides, CORS (ROADMAP M1).
#
# CONTENTS TO IMPLEMENT:
#   create_app(settings: Settings | None = None) -> FastAPI
#     1. settings = settings or get_settings(); configure_logging(settings.log_level)
#     2. app = FastAPI(title="VoiceGraph", lifespan=lifespan); app.state.settings = settings
#     3. CORSMiddleware(allow_origins=settings.cors_origins, allow_methods=[GET,POST,PUT,DELETE],
#        allow_headers=["content-type"], allow_credentials=False)   — never "*" with credentials
#     4. include routers: health, transcribe, workflows, runs (prefix /api) + ws_events
#     5. exception handlers: map PlannerError/GraphValidationError -> 422,
#        AudioValidationError -> 413/415, ToolNotAllowedError -> 403, others -> 500 with a
#        request_id (no stack traces to the client)
#     6. middleware adding a request_id to logs and the X-Request-ID response header
#   lifespan(app) -> AsyncIterator[None]   (@asynccontextmanager)
#     startup:  engine = make_engine(); create tables; event bus; gateway client connect (retry
#               with backoff, do NOT crash if the gateway is down — /api/health/ready reports it);
#               tool registry refresh; executor; scheduler.start()  (each from its milestone)
#     shutdown: scheduler.shutdown(); cancel running runs; gateway.close(); engine.dispose()
#   Run with: uvicorn app.main:create_app --factory --reload
#   (No module-level `app = create_app()`: keeps import side-effect free for tests.)
#
# EDGE CASES & SAFETY: startup must not log secrets; CORS origins come only from settings;
#   if a service failed to start, dependent endpoints return 503 instead of crashing.
# TESTS: tests/integration/test_api.py builds the app with fake settings + dependency_overrides;
#   asserts routes exist, CORS headers for allowed origin only, error mapping.
# REFERENCES: FastAPI docs "Lifespan Events", "Bigger Applications - Multiple Files",
#   "CORS (Cross-Origin Resource Sharing)", "Testing Dependencies with Overrides".
# =====================================================================================
"""FastAPI application factory."""

from __future__ import annotations

from fastapi import FastAPI

from app.config import Settings


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build and return the configured FastAPI application."""
    raise NotImplementedError("Milestone M1")


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """FastAPI application factory."""
#
# from __future__ import annotations
#
# import uuid
# from collections.abc import AsyncIterator, Awaitable, Callable
# from contextlib import asynccontextmanager
#
# import structlog
# from fastapi import FastAPI, Request, Response
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import JSONResponse
# from openai import APIConnectionError, APITimeoutError, RateLimitError
#
# from app.api import (
#     Services,
#     routes_health,
#     routes_runs,
#     routes_transcribe,
#     routes_workflows,
#     ws_events,
# )
# from app.config import Settings, get_settings
# from app.db.database import create_db_and_tables, make_engine
# from app.db.repositories import EventRepository, RunRepository, WorkflowRepository
# from app.llm.client import make_llm_client
# from app.llm.debugger import Debugger
# from app.llm.planner import Planner, PlannerError
# from app.logging import configure_logging, get_logger
# from app.mcp.gateway_client import GatewayClient, GatewayError
# from app.mcp.tool_registry import ToolNotAllowedError, ToolRegistry, load_allowlist
# from app.voice.audio_utils import AudioValidationError
# from app.voice.transcriber import TranscriptionError, make_transcriber
# from app.workflow.approvals import ApprovalGate, ApprovalNotPendingError
# from app.workflow.events import EventBus
# from app.workflow.executor import Executor, RetryNotAllowedError
# from app.workflow.graph import GraphValidationError
# from app.workflow.scheduler import WorkflowScheduler
#
# log = get_logger(__name__)
#
#
# # build_services: create every long-lived object in dependency order.
# # The gateway being down must NOT crash startup: we log it, /api/health/ready reports
# # "degraded", and the registry retries on the next list_allowed().
# async def build_services(settings: Settings) -> Services:
#     """Wire the real implementations together (production path)."""
#     engine = make_engine(settings.database_url)
#     create_db_and_tables(engine)
#     runs, events = RunRepository(engine), EventBus(EventRepository(engine))
#     gateway = GatewayClient(settings.mcp_gateway_url)
#     try:
#         await gateway.connect()
#     except GatewayError as exc:
#         log.warning("gateway_unavailable", error=str(exc))
#     registry = ToolRegistry(
#         gateway, load_allowlist(settings.tools_allowlist_path), settings.tool_catalog_ttl_s
#     )
#     approvals = ApprovalGate(events, settings.approval_timeout_s)
#     executor = Executor(
#         registry,
#         gateway,
#         events,
#         approvals,
#         runs,
#         settings.max_parallel_steps,
#         settings.max_run_seconds,
#     )
#     llm = make_llm_client(settings)
#     workflows = WorkflowRepository(engine)
#     return Services(
#         settings=settings,
#         engine=engine,
#         transcriber=make_transcriber(settings),
#         planner=Planner(
#             llm,
#             settings.planner_model,
#             settings.planner_prompt_version,
#             settings.planner_max_repairs,
#             settings.max_steps,
#             settings.planner_examples_path,
#         ),
#         debugger=Debugger(llm, settings.debugger_model, settings.debugger_prompt_version),
#         gateway=gateway,
#         registry=registry,
#         workflows=workflows,
#         runs=runs,
#         events=events,
#         approvals=approvals,
#         executor=executor,
#         scheduler=WorkflowScheduler(executor, workflows),
#     )
#
#
# async def shutdown_services(services: Services) -> None:
#     """Stop in reverse order: scheduler, running runs, gateway, database."""
#     if services.scheduler:
#         services.scheduler.shutdown()
#     for run_id in list(services.executor._tasks):
#         await services.executor.cancel(run_id)
#     await services.gateway.close()
#     services.engine.dispose()
#
#
# # Exception -> HTTP status. Services raise their OWN exceptions; this table is the one
# # place that decides what the client sees. Routes stay short.
# ERROR_STATUS: dict[type[Exception], int] = {
#     PlannerError: 422,
#     GraphValidationError: 422,
#     ToolNotAllowedError: 403,
#     ApprovalNotPendingError: 409,
#     RetryNotAllowedError: 409,
#     RateLimitError: 429,
#     GatewayError: 503,  # MCP gateway down: "try again later", not a bug
#     APITimeoutError: 504,  # LLM too slow (listed before its parent class below)
#     APIConnectionError: 502,  # LLM provider unreachable
# }
#
#
# def register_exception_handlers(app: FastAPI) -> None:
#     """Map service exceptions to JSON errors (never stack traces)."""
#
#     async def handle(request: Request, exc: Exception) -> JSONResponse:
#         if isinstance(exc, AudioValidationError):
#             return JSONResponse({"detail": exc.message}, status_code=exc.status_code)
#         if isinstance(exc, TranscriptionError):
#             return JSONResponse({"detail": str(exc)}, status_code=exc.status_code or 502)
#         status = next((s for t, s in ERROR_STATUS.items() if isinstance(exc, t)), 500)
#         body: dict[str, object] = {"detail": "internal error" if status == 500 else str(exc)}
#         if isinstance(exc, PlannerError):
#             body["raw_excerpt"] = exc.raw_output_excerpt
#         return JSONResponse(body, status_code=status)
#
#     for exc_type in [*ERROR_STATUS, AudioValidationError, TranscriptionError]:
#         app.add_exception_handler(exc_type, handle)
#
#
# async def request_id_middleware(
#     request: Request, call_next: Callable[[Request], Awaitable[Response]]
# ) -> Response:
#     """Give every request an id: in all its log lines and in the X-Request-ID header."""
#     request_id = uuid.uuid4().hex[:12]
#     structlog.contextvars.bind_contextvars(request_id=request_id)
#     try:
#         response = await call_next(request)
#     finally:
#         structlog.contextvars.unbind_contextvars("request_id")
#     response.headers["X-Request-ID"] = request_id
#     return response
#
#
# # create_app: a FACTORY (no module-level `app = ...`), so importing this module has no
# # side effects and tests can build as many apps as they like.
# # Run with: uv run uvicorn app.main:create_app --factory --reload
# def create_app(settings: Settings | None = None, services: Services | None = None) -> FastAPI:
#     """Build and return the configured FastAPI application."""
#     settings = settings or get_settings()
#     configure_logging(settings.log_level)
#
#     @asynccontextmanager
#     async def lifespan(app: FastAPI) -> AsyncIterator[None]:
#         # Code before `yield` = startup, after = shutdown. Tests pass ready-made fakes.
#         app.state.services = services or await build_services(settings)
#         if app.state.services.scheduler:
#             app.state.services.scheduler.start()
#         yield
#         if services is None:
#             await shutdown_services(app.state.services)
#
#     app = FastAPI(title="VoiceGraph", lifespan=lifespan)
#     app.state.settings = settings
#     app.add_middleware(
#         CORSMiddleware,
#         allow_origins=settings.cors_origins,
#         allow_credentials=False,
#         allow_methods=["GET", "POST", "PUT", "DELETE"],
#         allow_headers=["content-type"],
#     )
#     app.middleware("http")(request_id_middleware)
#     for module in (routes_health, routes_transcribe, routes_workflows, routes_runs, ws_events):
#         app.include_router(module.router)
#     app.include_router(routes_health.tools_router)
#     register_exception_handlers(app)
#     return app
