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


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Tests for app.voice.audio_utils."""
#
# import pytest
#
# from app.voice.audio_utils import (
#     AudioValidationError,
#     normalise_content_type,
#     sniff_format,
#     validate_audio,
# )
#
# WEBM = b"\x1a\x45\xdf\xa3" + b"\x00" * 60  # tiny synthetic "webm": magic bytes + padding
#
#
# def test_exactly_max_bytes_is_accepted() -> None:
#     assert validate_audio(WEBM, "audio/webm", max_bytes=len(WEBM)) == "audio/webm"
#
#
# def test_one_byte_over_max_returns_413() -> None:
#     with pytest.raises(AudioValidationError) as err:
#         validate_audio(WEBM, "audio/webm", max_bytes=len(WEBM) - 1)
#     assert err.value.status_code == 413
#
#
# def test_empty_upload_returns_422() -> None:
#     with pytest.raises(AudioValidationError) as err:
#         validate_audio(b"", "audio/webm", max_bytes=100)
#     assert err.value.status_code == 422
#
#
# def test_codec_parameter_is_ignored() -> None:
#     assert normalise_content_type("Audio/WebM;codecs=opus") == "audio/webm"
#     assert validate_audio(WEBM, "audio/webm;codecs=opus", 1000) == "audio/webm"
#
#
# def test_non_audio_type_returns_415() -> None:
#     with pytest.raises(AudioValidationError) as err:
#         validate_audio(b"hello", "text/plain", 1000)
#     assert err.value.status_code == 415
#
#
# def test_declared_type_must_match_magic_bytes() -> None:
#     assert sniff_format(WEBM) == "webm"
#     with pytest.raises(AudioValidationError) as err:
#         validate_audio(WEBM, "audio/wav", 1000)
#     assert err.value.status_code == 415
