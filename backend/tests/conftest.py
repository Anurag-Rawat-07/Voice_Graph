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
