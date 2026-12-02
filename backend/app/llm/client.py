# =====================================================================================
# backend/app/llm/client.py
# PURPOSE: build AsyncOpenAI clients pointed at OpenAI-compatible endpoints (Groq, Cerebras,
#   Ollama) purely from settings, plus a shared retry-with-backoff helper for 429/5xx.
# MILESTONE: M2 (STT client + backoff), M3 (LLM client).
# LEARN FIRST: base_url-compatible APIs, exponential backoff with jitter, Retry-After header,
#   timeouts (ROADMAP M2/M3).
#
# CONTENTS TO IMPLEMENT:
#   def make_llm_client(settings: Settings) -> AsyncOpenAI
#       AsyncOpenAI(base_url=settings.llm_base_url, api_key=settings.llm_api_key
#       .get_secret_value(), timeout=settings.llm_timeout_s, max_retries=0)
#       (max_retries=0 because we control retries ourselves for consistent logging)
#   def make_stt_client(settings: Settings) -> AsyncOpenAI     — same with stt_* settings
#   async def with_backoff(fn: Callable[[], Awaitable[T]], *, attempts: int = 4,
#                          base_delay_s: float = 0.5, max_delay_s: float = 8.0) -> T
#       retry when the error is RateLimitError, APITimeoutError, APIConnectionError or
#       APIStatusError with status >= 500; honour Retry-After if present; delay =
#       min(max, base * 2**n) * random.uniform(0.5, 1.5); log each retry (no secrets);
#       re-raise the last error. Never retry 400/401/403/422.
#   def is_retryable(exc: BaseException) -> bool
#
# EDGE CASES & SAFETY: keys only via SecretStr; never log request bodies at INFO; a missing key
#   should fail at startup, not mid-request; tests NEVER hit real endpoints (respx or fakes).
# TESTS: unit tests for is_retryable/with_backoff can live in test_planner.py or a new
#   test_client.py (fake async fn failing twice with 429 then succeeding; 401 not retried).
# REFERENCES: openai-python README ("Configuring the HTTP client", "Retries", "Timeouts");
#   Groq docs "OpenAI Compatibility"; Cerebras docs "OpenAI compatibility"; Ollama docs
#   "OpenAI compatibility"; AWS Architecture Blog "Exponential Backoff And Jitter".
# =====================================================================================
"""OpenAI-compatible client factories and retry helper."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import TypeVar

from openai import AsyncOpenAI

from app.config import Settings

T = TypeVar("T")


def make_llm_client(settings: Settings) -> AsyncOpenAI:
    """Client for the planner/debugger LLM endpoint."""
    raise NotImplementedError("Milestone M3")


def make_stt_client(settings: Settings) -> AsyncOpenAI:
    """Client for the speech-to-text endpoint."""
    raise NotImplementedError("Milestone M2")


def is_retryable(exc: BaseException) -> bool:
    """True for rate limits, timeouts, connection errors and 5xx responses."""
    raise NotImplementedError("Milestone M2")


async def with_backoff(
    fn: Callable[[], Awaitable[T]],
    *,
    attempts: int = 4,
    base_delay_s: float = 0.5,
    max_delay_s: float = 8.0,
) -> T:
    """Call fn, retrying retryable errors with exponential backoff and jitter."""
    raise NotImplementedError("Milestone M2")
