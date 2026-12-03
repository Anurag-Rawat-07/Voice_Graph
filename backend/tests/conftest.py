# =====================================================================================
# backend/tests/conftest.py
# PURPOSE: shared pytest fixtures and fakes so NO test ever calls a real LLM, STT provider or MCP
#   gateway (CLAUDE.md hard restriction). Real-provider tests are opt-in via GATEWAY=1 / EVALS=1.
# MILESTONE: grows with each milestone (M1 settings, M2 transcriber, M3 LLM, M4 gateway,
#   M5 db/executor).
# LEARN FIRST: pytest fixtures and scopes, fakes vs mocks, FastAPI dependency_overrides,
#   pytest-asyncio auto mode (ROADMAP M1, M9).
#
# CONTENTS TO IMPLEMENT:
#   settings() -> Settings            — Settings(...) built from explicit test values
#                                       (fake URLs like http://llm.test, model "test-model"),
#                                       never from the developer's .env
#   class FakeTranscriber              — returns a fixed TranscriptionResult; can be told to raise
#   class FakeLLM                      — queue of canned chat completion strings (valid JSON,
#                                        invalid JSON, fenced JSON) consumed in order; records the
#                                        messages it received (to assert prompt content)
#   class FakeGateway                  — in-memory tools: list_tools() returns specs; call_tool()
#                                        returns scripted results, delays (asyncio.sleep), errors
#                                        or timeouts per tool; records every call (to assert that
#                                        destructive tools were NOT called without approval)
#   allowlist() -> dict                — small allowlist: notes list_notes (read), create_note
#                                        (write), delete_note (destructive)
#   engine()                           — in-memory SQLite (sqlite:// + StaticPool), tables created
#   app_client(settings, fakes) -> TestClient  — create_app(settings) with dependency_overrides
#   Opt-in helpers: `requires_gateway = pytest.mark.skipif(os.getenv("GATEWAY") != "1", ...)`
#                   `requires_evals = pytest.mark.skipif(os.getenv("EVALS") != "1", ...)`
#
# EDGE CASES & SAFETY: fixtures must not read .env (pass _env_file=None to Settings); clear any
#   lru_cache on get_settings between tests.
# TESTS: n/a (this is test infrastructure).
# REFERENCES: pytest docs "Fixtures", "How to use skip and xfail"; pytest-asyncio docs "Modes";
#   FastAPI docs "Testing Dependencies with Overrides".
# =====================================================================================
"""Shared fixtures and fakes for backend tests."""

from __future__ import annotations

import os

import pytest

requires_gateway = pytest.mark.skipif(
    os.getenv("GATEWAY") != "1", reason="opt-in: set GATEWAY=1 with a running MCP gateway"
)
requires_evals = pytest.mark.skipif(
    os.getenv("EVALS") != "1", reason="opt-in: set EVALS=1 to call a real (free-tier) LLM"
)


class FakeTranscriber:
    """Scripted transcriber. TODO(M2): implement transcribe() returning a fixed result."""


class FakeLLM:
    """Scripted OpenAI-compatible chat client. TODO(M3): queue of responses + call log."""


class FakeGateway:
    """In-memory MCP gateway. TODO(M4): scripted tools, delays, errors, call log."""


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Shared fixtures and fakes for backend tests."""
#
# from __future__ import annotations
#
# import asyncio
# import os
# from collections.abc import Awaitable, Callable, Iterator
# from types import SimpleNamespace
# from typing import Any
#
# import pytest
# from fastapi.testclient import TestClient
# from sqlalchemy.engine import Engine
#
# from app.api import Services
# from app.config import Settings
# from app.db.database import create_db_and_tables, make_engine
# from app.db.repositories import EventRepository, RunRepository, WorkflowRepository
# from app.llm.debugger import Debugger
# from app.llm.planner import Planner
# from app.main import create_app
# from app.mcp.gateway_client import (
#     GatewayError,
#     GatewayTimeoutError,
#     GatewayToolSpec,
#     ToolCallResult,
# )
# from app.mcp.tool_registry import AllowlistEntry, ToolRegistry
# from app.voice.transcriber import TranscriptionResult
# from app.workflow.approvals import ApprovalGate
# from app.workflow.events import EventBus
# from app.workflow.executor import Executor
# from app.workflow.models import RiskLevel, Step
#
# requires_gateway = pytest.mark.skipif(
#     os.getenv("GATEWAY") != "1", reason="opt-in: set GATEWAY=1 with a running MCP gateway"
# )
# requires_evals = pytest.mark.skipif(
#     os.getenv("EVALS") != "1", reason="opt-in: set EVALS=1 to call a real (free-tier) LLM"
# )
#
#
# # make_settings: explicit fake values; _env_file=None means the developer's .env is NEVER
# # read by tests (no real keys, no real URLs).
# def make_settings(**overrides: Any) -> Settings:
#     """Settings for tests."""
#     values: dict[str, Any] = {
#         "groq_api_key": "test-key",
#         "stt_base_url": "http://stt.test",
#         "stt_model": "test-stt",
#         "llm_base_url": "http://llm.test",
#         "llm_api_key": "test-key",
#         "planner_model": "test-model",
#         "debugger_model": "test-model",
#         "mcp_gateway_url": "http://gateway.test/mcp",
#         "database_url": "sqlite://",
#         "cors_origins": "http://localhost:5173",
#     }
#     values.update(overrides)
#     return Settings(_env_file=None, **values)
#
#
# def make_step(
#     step_id: str, deps: list[str] | None = None, tool: str = "list_notes", **extra: Any
# ) -> Step:
#     """Tiny helper to build a Step for graph/executor tests."""
#     return Step(
#         id=step_id,
#         name=step_id,
#         server="notes",
#         tool=tool,
#         arguments=extra.pop("arguments", {}),
#         depends_on=deps or [],
#         **extra,
#     )
#
#
# class FakeTranscriber:
#     """Scripted transcriber: returns `result` (or raises `error`) and counts calls."""
#
#     def __init__(self, text: str = "save a note called groceries") -> None:
#         self.result = TranscriptionResult(text=text, language="en", duration_s=1.0)
#         self.error: Exception | None = None
#         self.calls = 0
#
#     async def transcribe(
#         self, audio: bytes, filename: str, content_type: str
#     ) -> TranscriptionResult:
#         self.calls += 1
#         if self.error:
#             raise self.error
#         return self.result
#
#
# # FakeLLM: looks like AsyncOpenAI from the planner's point of view:
# #   await client.chat.completions.create(...) -> obj.choices[0].message.content
# class FakeLLM:
#     """Scripted OpenAI-compatible chat client: queue of responses + call log."""
#
#     def __init__(self, responses: list[str]) -> None:
#         self.responses = list(responses)
#         self.calls: list[list[dict[str, Any]]] = []
#         self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))
#
#     async def _create(self, **kwargs: Any) -> Any:
#         self.calls.append([dict(m) for m in kwargs["messages"]])
#         content = self.responses.pop(0)
#         return SimpleNamespace(
#             choices=[SimpleNamespace(message=SimpleNamespace(content=content))]
#         )
#
#
# Handler = Callable[[dict[str, Any]], Awaitable[ToolCallResult]]
#
#
# async def _ok(args: dict[str, Any]) -> ToolCallResult:
#     return ToolCallResult(ok=True, content={"echo": args})
#
#
# # FakeGateway: in-memory tools. `handlers[name]` decides what a call does (succeed, sleep,
# # raise). `calls` records every call so tests can assert "delete_note was NOT called".
# class FakeGateway:
#     """In-memory MCP gateway with scripted tools and a call log."""
#
#     def __init__(self, tool_names: list[str]) -> None:
#         self.connected = True
#         self.specs = [
#             GatewayToolSpec(name=n, input_schema={"type": "object"}) for n in tool_names
#         ]
#         self.handlers: dict[str, Handler] = {}
#         self.calls: list[tuple[str, dict[str, Any]]] = []
#         self.list_calls = 0
#
#     async def list_tools(self) -> list[GatewayToolSpec]:
#         self.list_calls += 1
#         return self.specs
#
#     async def call_tool(
#         self, name: str, arguments: dict[str, Any], timeout_s: float
#     ) -> ToolCallResult:
#         self.calls.append((name, arguments))
#         handler = self.handlers.get(name, _ok)
#         try:
#             return await asyncio.wait_for(handler(arguments), timeout_s)
#         except asyncio.TimeoutError as exc:  # behave like the real GatewayClient
#             raise GatewayTimeoutError(f"tool {name} timed out after {timeout_s}s") from exc
#
#     async def close(self) -> None:
#         self.connected = False
#
#
# def fail_then_succeed(failures: int) -> Handler:
#     """Handler raising a transient GatewayError `failures` times, then succeeding."""
#     state = {"left": failures}
#
#     async def handler(args: dict[str, Any]) -> ToolCallResult:
#         if state["left"] > 0:
#             state["left"] -= 1
#             raise GatewayError("connection reset")
#         return ToolCallResult(ok=True, content="ok")
#
#     return handler
#
#
# NOTES_TOOLS = ["list_notes", "search_notes", "create_note", "delete_note", "drop_database"]
#
#
# @pytest.fixture
# def allowlist() -> dict[tuple[str, str], AllowlistEntry]:
#     """Small allowlist: read, write and destructive notes tools (drop_database is NOT listed)."""
#     rows = [
#         ("list_notes", RiskLevel.read),
#         ("search_notes", RiskLevel.read),
#         ("create_note", RiskLevel.write),
#         ("delete_note", RiskLevel.destructive),
#     ]
#     return {("notes", t): AllowlistEntry(server="notes", tool=t, risk=r) for t, r in rows}
#
#
# @pytest.fixture
# def fake_gateway() -> FakeGateway:
#     return FakeGateway(NOTES_TOOLS)
#
#
# @pytest.fixture
# async def registry(fake_gateway: FakeGateway, allowlist: Any) -> ToolRegistry:
#     reg = ToolRegistry(fake_gateway, allowlist, ttl_s=300)
#     await reg.refresh()
#     return reg
#
#
# @pytest.fixture
# def engine() -> Iterator[Engine]:
#     """In-memory SQLite with all tables (StaticPool, see make_engine)."""
#     eng = make_engine("sqlite://")
#     create_db_and_tables(eng)
#     yield eng
#     eng.dispose()
#
#
# @pytest.fixture
# def events(engine: Engine) -> EventBus:
#     return EventBus(EventRepository(engine))
#
#
# @pytest.fixture
# def approvals(events: EventBus) -> ApprovalGate:
#     return ApprovalGate(events, default_timeout_s=2.0)
#
#
# @pytest.fixture
# def executor(
#     registry: ToolRegistry,
#     fake_gateway: FakeGateway,
#     events: EventBus,
#     approvals: ApprovalGate,
#     engine: Engine,
# ) -> Executor:
#     return Executor(
#         registry,
#         fake_gateway,
#         events,
#         approvals,
#         RunRepository(engine),
#         max_parallel=4,
#         max_run_seconds=5,
#     )
#
#
# @pytest.fixture
# def fake_llm() -> FakeLLM:
#     return FakeLLM([])
#
#
# @pytest.fixture
# def services(
#     engine: Engine,
#     registry: ToolRegistry,
#     fake_gateway: FakeGateway,
#     events: EventBus,
#     approvals: ApprovalGate,
#     executor: Executor,
#     fake_llm: FakeLLM,
#     tmp_path: Any,
# ) -> Services:
#     """A Services container full of fakes (no network, no real keys)."""
#     settings = make_settings()
#     return Services(
#         settings=settings,
#         engine=engine,
#         transcriber=FakeTranscriber(),
#         planner=Planner(fake_llm, "test-model", "v1", 2, 15, tmp_path / "none.yaml"),
#         debugger=Debugger(fake_llm, "test-model", "v1"),
#         gateway=fake_gateway,
#         registry=registry,
#         workflows=WorkflowRepository(engine),
#         runs=executor.repo,
#         events=events,
#         approvals=approvals,
#         executor=executor,
#     )
#
#
# @pytest.fixture
# def app_client(services: Services) -> Iterator[TestClient]:
#     """TestClient around create_app(...) with the fake services; runs the lifespan."""
#     with TestClient(create_app(services.settings, services)) as client:
#         yield client
