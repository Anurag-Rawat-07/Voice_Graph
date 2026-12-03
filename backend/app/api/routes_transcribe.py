# =====================================================================================
# backend/app/api/routes_transcribe.py
# PURPOSE: receive a recorded audio clip from the browser and return its transcript.
# MILESTONE: M2.
# LEARN FIRST: multipart/form-data uploads, FastAPI UploadFile, streaming reads with a size cap,
#   HTTP status codes 413/415/422/429/502/504 (ROADMAP M2).
#
# CONTENTS TO IMPLEMENT:
#   POST /api/transcribe   (multipart field "file"; optional form field "language")
#     1. read at most settings.max_audio_bytes + 1 bytes (reject early, do not buffer unbounded)
#     2. audio_utils.validate_audio(data, file.content_type, settings.max_audio_bytes)
#        -> 413 too large, 415 unsupported type, 422 empty/too short
#     3. transcriber = Depends(get_transcriber)  (GroqWhisperTranscriber in prod, fake in tests)
#     4. result = await transcriber.transcribe(data, filename, content_type)
#     5. truncate/flag if len(text) > settings.max_transcript_chars (return a warning field)
#     6. log stt_ms (docs/LATENCY.md) — never log the audio or the full transcript at INFO
#     -> TranscriptionResult {text, language, duration_s, warnings[]}
#     Provider errors: 429 -> 429 with Retry-After passthrough; timeout -> 504; other -> 502.
#
# EDGE CASES & SAFETY: the transcript is untrusted user data; it is returned to the user for
#   review, never executed. Reject if content-type lies (sniff magic bytes in audio_utils).
# TESTS: test_api.py — happy path with FakeTranscriber; 413 for > MAX_AUDIO_MB; 415 for text/plain;
#   provider 429 mapped to 429.
# REFERENCES: FastAPI docs "Request Files"; Groq docs "Speech to Text"; OpenAI API reference
#   "Audio - Create transcription" (the compatible request shape).
# =====================================================================================
"""Speech-to-text endpoint."""

from __future__ import annotations

from fastapi import APIRouter, UploadFile

from app.voice.transcriber import TranscriptionResult

router = APIRouter(prefix="/api", tags=["voice"])


@router.post("/transcribe")
async def transcribe(file: UploadFile) -> TranscriptionResult:
    """Validate an uploaded audio clip and return its transcript."""
    raise NotImplementedError("Milestone M2")


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Speech-to-text endpoint."""
#
# from __future__ import annotations
#
# import time
#
# from fastapi import APIRouter, UploadFile
#
# from app.api import ServicesDep
# from app.logging import get_logger
# from app.voice.audio_utils import validate_audio
# from app.voice.transcriber import TranscriptionResult
#
# router = APIRouter(prefix="/api", tags=["voice"])
# log = get_logger(__name__)
#
#
# # A thin route: read -> validate -> call the service -> return.
# # Errors (AudioValidationError, TranscriptionError) are turned into HTTP responses by the
# # exception handlers in app/main.py, so this function only describes the happy path.
# @router.post("/transcribe")
# async def transcribe(file: UploadFile, services: ServicesDep) -> TranscriptionResult:
#     """Validate an uploaded audio clip and return its transcript."""
#     settings = services.settings
#     # Read at most max+1 bytes: enough to know "too large" without buffering a huge file.
#     data = await file.read(settings.max_audio_bytes + 1)
#     content_type = validate_audio(data, file.content_type, settings.max_audio_bytes)
#     started = time.perf_counter()
#     result = await services.transcriber.transcribe(data, "speech.webm", content_type)
#     log.info(
#         "transcribed", stt_ms=int((time.perf_counter() - started) * 1000), chars=len(result.text)
#     )  # never log the audio or the text itself
#     if len(result.text) > settings.max_transcript_chars:
#         result.text = result.text[: settings.max_transcript_chars]
#         result.warnings.append(f"transcript truncated to {settings.max_transcript_chars} chars")
#     return result
