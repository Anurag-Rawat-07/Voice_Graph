# =====================================================================================
# backend/tests/unit/test_config.py
# PURPOSE: prove Settings reads env vars into typed fields and fails loudly when required ones
#   are missing — so no module ever needs a hard-coded model name or URL.
# MILESTONE: M1.
# LEARN FIRST: pytest monkeypatch.setenv, pydantic ValidationError (ROADMAP M1).
# CONTENTS TO IMPLEMENT: the test functions below (remove `pytestmark` when starting M1).
# EDGE CASES & SAFETY: build Settings with _env_file=None so the developer's .env is never read.
# REFERENCES: pytest docs "monkeypatch"; Pydantic docs "Settings Management".
# =====================================================================================
"""Tests for app.config."""

import pytest

from app.config import Settings, get_settings  # noqa: F401  (used once implemented)

pytestmark = pytest.mark.skip(reason="TODO(M1): implement app.config")


def test_reads_required_values_from_env() -> None:
    """PLANNER_MODEL / LLM_BASE_URL etc. from env land in the right typed fields."""


def test_missing_model_name_raises_validation_error() -> None:
    """No default model names: a missing PLANNER_MODEL raises ValidationError."""


def test_cors_origins_comma_separated_string_becomes_list() -> None:
    """'http://a,http://b' -> ['http://a', 'http://b']."""


def test_limits_have_safe_defaults_and_bounds() -> None:
    """MAX_AUDIO_MB defaults to 10, MAX_STEPS to 15; 0 or negative is rejected."""


def test_secrets_are_not_in_repr() -> None:
    """repr(settings) never contains the API key value."""


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Tests for app.config."""
#
# import pytest
# from pydantic import ValidationError
#
# from app.config import Settings
# from tests.conftest import make_settings
#
#
# def _base() -> dict[str, str]:
#     """Minimal required values, passed as keyword arguments."""
#     return {
#         "groq_api_key": "k",
#         "stt_base_url": "http://s",
#         "stt_model": "m",
#         "llm_base_url": "http://l",
#         "llm_api_key": "k",
#         "planner_model": "p",
#         "debugger_model": "d",
#         "mcp_gateway_url": "http://g",
#         "database_url": "sqlite://",
#     }
#
#
# def test_reads_required_values_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
#     # monkeypatch.setenv sets an env var for this test only. Values arrive as strings and
#     # pydantic converts them ("7" -> 7).
#     monkeypatch.setenv("PLANNER_MODEL", "env-model")
#     monkeypatch.setenv("MAX_STEPS", "7")
#     values = {k: v for k, v in _base().items() if k != "planner_model"}
#     s = Settings(_env_file=None, **values)
#     assert s.planner_model == "env-model"
#     assert s.max_steps == 7
#
#
# def test_missing_model_name_raises_validation_error(monkeypatch: pytest.MonkeyPatch) -> None:
#     monkeypatch.delenv("PLANNER_MODEL", raising=False)
#     values = {k: v for k, v in _base().items() if k != "planner_model"}
#     with pytest.raises(ValidationError):
#         Settings(_env_file=None, **values)
#
#
# def test_cors_origins_comma_separated_string_becomes_list() -> None:
#     s = make_settings(cors_origins="http://a, http://b")
#     assert s.cors_origins == ["http://a", "http://b"]
#
#
# def test_limits_have_safe_defaults_and_bounds() -> None:
#     s = make_settings()
#     assert (s.max_audio_mb, s.max_steps) == (10, 15)
#     assert s.max_audio_bytes == 10 * 1024 * 1024
#     with pytest.raises(ValidationError):
#         make_settings(max_steps=0)
#
#
# def test_secrets_are_not_in_repr() -> None:
#     s = make_settings(groq_api_key="super-secret-value")
#     assert "super-secret-value" not in repr(s)
