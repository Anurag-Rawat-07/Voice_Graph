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


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """OpenAI-compatible client factories and retry helper."""
#
# from __future__ import annotations
#
# import asyncio
# import random
# from collections.abc import Awaitable, Callable
# from typing import TypeVar
#
# from openai import (
#     APIConnectionError,
#     APIStatusError,
#     APITimeoutError,
#     AsyncOpenAI,
#     RateLimitError,
# )
#
# from app.config import Settings
# from app.logging import get_logger
#
# T = TypeVar("T")
# log = get_logger(__name__)
#
#
# # Factories: the ONLY place a key is unwrapped with get_secret_value().
# # max_retries=0 because with_backoff() below does the retrying (one place, one log format).
# def make_llm_client(settings: Settings) -> AsyncOpenAI:
#     """Client for the planner/debugger LLM endpoint."""
#     return AsyncOpenAI(
#         base_url=settings.llm_base_url,
#         api_key=settings.llm_api_key.get_secret_value(),
#         timeout=settings.llm_timeout_s,
#         max_retries=0,
#     )
#
#
# def make_stt_client(settings: Settings) -> AsyncOpenAI:
#     """Client for the speech-to-text endpoint."""
#     return AsyncOpenAI(
#         base_url=settings.stt_base_url,
#         api_key=settings.groq_api_key.get_secret_value(),
#         timeout=settings.stt_timeout_s,
#         max_retries=0,
#     )
#
#
# # is_retryable: retry only errors that may succeed later.
# #   429 (rate limit), timeouts, dropped connections, 5xx server errors -> yes
# #   400/401/403/422 (our request is wrong) -> no, retrying would fail the same way.
# # NOTE: RateLimitError and APITimeoutError are subclasses of the broader classes, so
# # check them first.
# def is_retryable(exc: BaseException) -> bool:
#     """True for rate limits, timeouts, connection errors and 5xx responses."""
#     if isinstance(exc, (RateLimitError, APITimeoutError, APIConnectionError)):
#         return True
#     return isinstance(exc, APIStatusError) and exc.status_code >= 500
#
#
# def _retry_after_s(exc: BaseException) -> float | None:
#     """Seconds from a Retry-After header, if the provider sent one."""
#     if isinstance(exc, APIStatusError):
#         value = exc.response.headers.get("retry-after")
#         if value and value.replace(".", "", 1).isdigit():
#             return float(value)
#     return None
#
#
# # with_backoff: exponential backoff + jitter.
# #   delay = min(max_delay, base * 2**n) * random(0.5..1.5)
# # Jitter spreads retries out so many clients don't hammer the API at the same instant.
# # `fn` is a zero-argument function returning a NEW awaitable each time (a coroutine can
# # only be awaited once), e.g. `lambda: client.chat.completions.create(...)`.
# async def with_backoff(
#     fn: Callable[[], Awaitable[T]],
#     *,
#     attempts: int = 4,
#     base_delay_s: float = 0.5,
#     max_delay_s: float = 8.0,
# ) -> T:
#     """Call fn, retrying retryable errors with exponential backoff and jitter."""
#     for attempt in range(attempts):
#         try:
#             return await fn()
#         except Exception as exc:
#             if attempt == attempts - 1 or not is_retryable(exc):
#                 raise
#             delay = _retry_after_s(exc) or min(max_delay_s, base_delay_s * 2**attempt)
#             delay *= random.uniform(0.5, 1.5)  # [noqa: S311 ](jitter, not cryptography)
#             log.warning("retrying", error=type(exc).__name__, attempt=attempt + 1, delay=delay)
#             await asyncio.sleep(delay)
#     raise RuntimeError("unreachable")  # loop always returns or raises
