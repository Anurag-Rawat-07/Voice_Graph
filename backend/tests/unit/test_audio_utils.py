# =====================================================================================
# backend/tests/unit/test_audio_utils.py
# PURPOSE: upload validation rejects bad audio BEFORE any provider is called.
# MILESTONE: M2.
# LEARN FIRST: boundary-value testing, magic bytes (ROADMAP M2).
# CONTENTS TO IMPLEMENT: the tests below (remove `pytestmark` when starting M2).
# EDGE CASES & SAFETY: use tiny synthetic byte strings (e.g. webm header + padding), no real
#   recordings in the repo.
# REFERENCES: pytest docs "Parametrizing tests".
# =====================================================================================
"""Tests for app.voice.audio_utils."""

import pytest

from app.voice.audio_utils import (  # noqa: F401  (used once implemented)
    AudioValidationError,
    normalise_content_type,
    sniff_format,
    validate_audio,
)

pytestmark = pytest.mark.skip(reason="TODO(M2): implement app.voice.audio_utils")


def test_exactly_max_bytes_is_accepted() -> None:
    """len == max_bytes passes; boundary value."""


def test_one_byte_over_max_returns_413() -> None:
    """len == max_bytes + 1 raises AudioValidationError with status 413."""


def test_empty_upload_returns_422() -> None:
    """b'' is rejected."""


def test_codec_parameter_is_ignored() -> None:
    """'audio/webm;codecs=opus' normalises to 'audio/webm' and is accepted."""


def test_non_audio_type_returns_415() -> None:
    """'text/plain' is rejected."""


def test_declared_type_must_match_magic_bytes() -> None:
    """A webm header declared as audio/wav is rejected with 415."""
