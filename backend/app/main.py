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
