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
