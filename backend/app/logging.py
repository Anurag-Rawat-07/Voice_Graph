# =====================================================================================
# backend/app/logging.py
# PURPOSE: configure structlog to emit one JSON object per log line, with request/run correlation
#   (request_id, run_id, step_id) so a whole run can be followed with one grep / jq filter.
# MILESTONE: M1 (setup), M5 (run_id/step_id binding in the executor).
# LEARN FIRST: structured logging, structlog processors, contextvars (ROADMAP M1).
#
# CONTENTS TO IMPLEMENT:
#   configure_logging(level: str, json_output: bool = True) -> None
#     - processors: merge_contextvars, add_log_level, TimeStamper(fmt="iso", utc=True),
#       StackInfoRenderer, format_exc_info, redact_secrets, JSONRenderer (or ConsoleRenderer
#       when json_output=False for local dev).
#     - also route stdlib logging (uvicorn) through structlog so everything is JSON.
#   get_logger(name: str) -> structlog BoundLogger
#   bind_run_context(run_id: str, step_id: str | None = None) -> None
#     - structlog.contextvars.bind_contextvars(...) — async-safe because contextvars follow tasks.
#   clear_run_context() -> None
#   redact_secrets(logger, method_name, event_dict) -> event_dict   (a structlog processor)
#     - replaces values of keys like "api_key", "authorization", "token" with "***".
#
# EDGE CASES & SAFETY: never log full audio, raw keys, or full prompts at INFO; truncate large
#   tool outputs (e.g. 2 KB) in logs; asyncio tasks inherit contextvars at creation time — bind
#   run_id BEFORE creating step tasks.
# TESTS: covered indirectly; optional test that redact_secrets masks "api_key" (M1).
# REFERENCES: structlog docs "Getting Started", "Context Variables", "Standard Library Logging".
# =====================================================================================
"""Structured JSON logging with run correlation."""

from __future__ import annotations

from collections.abc import MutableMapping
from typing import Any

import structlog


def configure_logging(level: str, json_output: bool = True) -> None:
    """Configure structlog + stdlib logging once at startup."""
    raise NotImplementedError("Milestone M1")


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """Return a logger bound with the module name."""
    raise NotImplementedError("Milestone M1")


def bind_run_context(run_id: str, step_id: str | None = None) -> None:
    """Attach run_id (and optionally step_id) to every following log line in this context."""
    raise NotImplementedError("Milestone M5")


def clear_run_context() -> None:
    """Remove run correlation fields from the current context."""
    raise NotImplementedError("Milestone M5")


def redact_secrets(
    logger: Any, method_name: str, event_dict: MutableMapping[str, Any]
) -> MutableMapping[str, Any]:
    """structlog processor that masks secret-looking keys."""
    raise NotImplementedError("Milestone M1")


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Structured JSON logging with run correlation."""
#
# from __future__ import annotations
#
# import logging
# import sys
# from collections.abc import MutableMapping
# from typing import Any
#
# import structlog
#
# SECRET_KEYS = ("api_key", "authorization", "token", "password", "secret")
#
#
# # redact_secrets: a structlog "processor" is just a function that receives the log event
# # as a dict and returns it (possibly changed). Every log line passes through it, so a key
# # such as api_key is masked even if someone logs it by mistake.
# def redact_secrets(
#     logger: Any, method_name: str, event_dict: MutableMapping[str, Any]
# ) -> MutableMapping[str, Any]:
#     """structlog processor that masks secret-looking keys."""
#     for key in list(event_dict):
#         if any(word in key.lower() for word in SECRET_KEYS):
#             event_dict[key] = "***"
#     return event_dict
#
#
# # configure_logging: build the processor pipeline once at startup.
# #   merge_contextvars -> adds run_id/step_id bound with bind_run_context()
# #   add_log_level / TimeStamper -> "level" and "timestamp" fields
# #   JSONRenderer -> one JSON object per line (easy to grep / jq)
# # The stdlib part routes uvicorn's own logs through the same format.
# def configure_logging(level: str, json_output: bool = True) -> None:
#     """Configure structlog + stdlib logging once at startup."""
#     renderer: Any = (
#         structlog.processors.JSONRenderer() if json_output else structlog.dev.ConsoleRenderer()
#     )
#     structlog.configure(
#         processors=[
#             structlog.contextvars.merge_contextvars,
#             structlog.processors.add_log_level,
#             structlog.processors.TimeStamper(fmt="iso", utc=True),
#             structlog.processors.StackInfoRenderer(),
#             structlog.processors.format_exc_info,
#             redact_secrets,
#             renderer,
#         ],
#         wrapper_class=structlog.make_filtering_bound_logger(logging.getLevelName(level.upper())),
#         cache_logger_on_first_use=True,
#     )
#     logging.basicConfig(level=level.upper(), stream=sys.stdout, format="%(message)s")
#
#
# def get_logger(name: str) -> structlog.stdlib.BoundLogger:
#     """Return a logger bound with the module name."""
#     logger: structlog.stdlib.BoundLogger = structlog.get_logger(name).bind(logger=name)
#     return logger
#
#
# # bind_run_context: contextvars are copied into every asyncio task created AFTER binding,
# # so binding run_id at the start of Executor.run makes every step's logs carry it.
# def bind_run_context(run_id: str, step_id: str | None = None) -> None:
#     """Attach run_id (and optionally step_id) to every following log line in this context."""
#     if step_id is None:
#         structlog.contextvars.bind_contextvars(run_id=run_id)
#     else:
#         structlog.contextvars.bind_contextvars(run_id=run_id, step_id=step_id)
#
#
# def clear_run_context() -> None:
#     """Remove run correlation fields from the current context."""
#     structlog.contextvars.unbind_contextvars("run_id", "step_id")
