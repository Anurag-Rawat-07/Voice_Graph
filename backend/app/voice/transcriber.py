# =====================================================================================
# backend/app/voice/transcriber.py
# PURPOSE: turn validated audio bytes into text. Defines a `Transcriber` Protocol so routes depend
#   on an interface; production uses Groq Whisper via the OpenAI-compatible audio API, tests use
#   a fake, and an optional local Whisper can be swapped in for offline use.
# MILESTONE: M2.
# LEARN FIRST: typing.Protocol, the OpenAI-compatible "audio.transcriptions.create" call, async
#   clients, timeouts and retry with backoff on 429/5xx (ROADMAP M2).
#
# CONTENTS TO IMPLEMENT:
#   class TranscriptionResult(BaseModel):
#       text: str; language: str | None; duration_s: float | None; warnings: list[str] = []
#   class TranscriptionError(Exception): carries `retryable: bool` and `status_code: int | None`
#   class Transcriber(Protocol):
#       async def transcribe(self, audio: bytes, filename: str, content_type: str)
#           -> TranscriptionResult
#   class GroqWhisperTranscriber:
#       __init__(client: AsyncOpenAI, model: str)   — client from llm/client.make_stt_client
#       transcribe(...): client.audio.transcriptions.create(model=self.model,
#           file=(filename, audio, content_type), response_format="verbose_json"?) — check which
#           response formats your provider supports; wrap with with_backoff(); map errors:
#           RateLimitError -> TranscriptionError(retryable=True, 429); APITimeoutError -> 504;
#           others -> 502. Strip whitespace; empty text -> warning "no speech detected".
#   class LocalWhisperTranscriber (OPTIONAL, M2 stretch): same interface using a local model.
#       Needs a new dependency -> ask + ADR first. Leave unimplemented otherwise.
#   def make_transcriber(settings: Settings) -> Transcriber   — factory used by the lifespan.
#
# EDGE CASES & SAFETY: never log audio or API keys; enforce settings.stt_timeout_s; the returned
#   text is untrusted user data (shown for review, never executed).
# TESTS: test_api.py with a FakeTranscriber; a respx-mocked test for GroqWhisperTranscriber error
#   mapping (429 -> retryable) can live in tests/unit (add test_transcriber.py when implementing).
# REFERENCES: Python docs "typing.Protocol"; Groq docs "Speech to Text"; openai-python README
#   ("Async usage", "Handling errors", "Retries", "Timeouts").
# =====================================================================================
"""Transcriber protocol and implementations."""

from __future__ import annotations

from typing import Protocol

from openai import AsyncOpenAI
from pydantic import BaseModel

from app.config import Settings


class TranscriptionResult(BaseModel):
    """Transcript returned to the client. TODO(M2): text, language, duration_s, warnings."""


class TranscriptionError(Exception):
    """STT provider failure. TODO(M2): add retryable: bool and status_code: int | None."""


class Transcriber(Protocol):
    """Anything that can turn audio bytes into a transcript."""

    async def transcribe(
        self, audio: bytes, filename: str, content_type: str
    ) -> TranscriptionResult:
        """Transcribe one audio clip."""
        ...


class GroqWhisperTranscriber:
    """Whisper via Groq's OpenAI-compatible audio transcription endpoint."""

    def __init__(self, client: AsyncOpenAI, model: str) -> None:
        """Store the injected client and the model id (from settings, never hard-coded)."""
        raise NotImplementedError("Milestone M2")

    async def transcribe(
        self, audio: bytes, filename: str, content_type: str
    ) -> TranscriptionResult:
        """Send audio to the provider and normalise the result/errors."""
        raise NotImplementedError("Milestone M2")


class LocalWhisperTranscriber:
    """Optional offline transcriber. Requires a new dependency: ask + ADR before implementing."""

    async def transcribe(
        self, audio: bytes, filename: str, content_type: str
    ) -> TranscriptionResult:
        """Transcribe locally."""
        raise NotImplementedError("Milestone M2 (optional)")


def make_transcriber(settings: Settings) -> Transcriber:
    """Build the configured transcriber."""
    raise NotImplementedError("Milestone M2")


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Transcriber protocol and implementations."""
#
# from __future__ import annotations
#
# from typing import Any, Protocol
#
# from openai import APIStatusError, APITimeoutError, AsyncOpenAI, RateLimitError
# from pydantic import BaseModel
#
# from app.config import Settings
# from app.llm.client import make_stt_client, with_backoff
#
#
# class TranscriptionResult(BaseModel):
#     """Transcript returned to the client (for review: it is never executed)."""
#
#     text: str
#     language: str | None = None
#     duration_s: float | None = None
#     warnings: list[str] = []
#
#
# class TranscriptionError(Exception):
#     """STT provider failure, mapped to an HTTP status by the route."""
#
#     def __init__(self, message: str, retryable: bool, status_code: int | None) -> None:
#         """status_code: 429 rate limited, 504 timeout, 502 anything else."""
#         super().__init__(message)
#         self.retryable = retryable
#         self.status_code = status_code
#
#
# # Transcriber is a Protocol ("structural typing"): ANY class with a matching
# # transcribe() method counts as a Transcriber - no inheritance needed. That is how the
# # FakeTranscriber in tests can replace the real one.
# class Transcriber(Protocol):
#     """Anything that can turn audio bytes into a transcript."""
#
#     async def transcribe(
#         self, audio: bytes, filename: str, content_type: str
#     ) -> TranscriptionResult:
#         """Transcribe one audio clip."""
#         ...
#
#
# class GroqWhisperTranscriber:
#     """Whisper via Groq's OpenAI-compatible audio transcription endpoint."""
#
#     def __init__(self, client: AsyncOpenAI, model: str) -> None:
#         """Store the injected client and the model id (from settings, never hard-coded)."""
#         self.client = client
#         self.model = model
#
#     # transcribe: the openai SDK accepts file=(filename, bytes, content_type).
#     # verbose_json also returns language + duration. Provider errors are translated into
#     # our own TranscriptionError so the route does not depend on openai's classes.
#     async def transcribe(
#         self, audio: bytes, filename: str, content_type: str
#     ) -> TranscriptionResult:
#         """Send audio to the provider and normalise the result/errors."""
#         try:
#             resp: Any = await with_backoff(
#                 lambda: self.client.audio.transcriptions.create(
#                     model=self.model,
#                     file=(filename, audio, content_type),
#                     response_format="verbose_json",
#                 ),
#                 attempts=2,
#             )
#         except RateLimitError as exc:
#             raise TranscriptionError("Speech service is rate limited", True, 429) from exc
#         except APITimeoutError as exc:
#             raise TranscriptionError("Speech service timed out", True, 504) from exc
#         except APIStatusError as exc:
#             raise TranscriptionError(
#                 f"Speech service error {exc.status_code}", False, 502
#             ) from exc
#         text = (getattr(resp, "text", "") or "").strip()
#         return TranscriptionResult(
#             text=text,
#             language=getattr(resp, "language", None),
#             duration_s=getattr(resp, "duration", None),
#             warnings=[] if text else ["no speech detected"],
#         )
#
#
# class LocalWhisperTranscriber:
#     """Optional offline transcriber. Requires a new dependency: ask + ADR before implementing."""
#
#     async def transcribe(
#         self, audio: bytes, filename: str, content_type: str
#     ) -> TranscriptionResult:
#         """Transcribe locally (left unimplemented on purpose)."""
#         raise NotImplementedError("needs a local Whisper dependency - ask + ADR first")
#
#
# def make_transcriber(settings: Settings) -> Transcriber:
#     """Build the configured transcriber (called once in the app lifespan)."""
#     return GroqWhisperTranscriber(make_stt_client(settings), settings.stt_model)
