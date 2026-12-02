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
