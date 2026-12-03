# =====================================================================================
# backend/app/llm/debugger.py
# PURPOSE: explain a failed step in plain language and suggest a fix (new arguments), using the
#   debugger LLM. Suggestions are shown to the user and NEVER applied automatically.
# MILESTONE: M7.
# LEARN FIRST: error taxonomies, redaction, "explain don't act" prompt design (ROADMAP M7).
#
# CONTENTS TO IMPLEMENT:
#   class ErrorCategory(str, Enum): user_input | tool_error | transient | config | unknown
#   class DebugExplanation(BaseModel):
#       summary: str                 (1-2 sentences, plain language)
#       likely_cause: str
#       category: ErrorCategory
#       suggested_arguments: dict[str, Any] | None   (full new arguments for the step)
#       retry_recommended: bool
#       confidence: float (0..1)
#   class Debugger:
#     __init__(client: AsyncOpenAI, model: str, prompt_version: str)
#     async explain(step: Step, step_run: StepRun, tool: ToolInfo | None) -> DebugExplanation
#       build messages: system = prompts DEBUGGER_<version>; user = delimited blocks
#       <step>, <tool_schema>, <error>, <input>, <output_excerpt> (each truncated, e.g. 4 KB);
#       ask for JSON; validate; on invalid JSON one repair retry, then a generic fallback
#       explanation (category=unknown) rather than an error.
#     validate_suggestion(suggested: dict, tool: ToolInfo) -> list[str]
#       check suggested arguments against the tool's input schema; problems are shown in the UI.
#
# EDGE CASES & SAFETY: redact secret-looking values in inputs/errors before sending; error text
#   and tool output are untrusted (may contain injection) — delimited and labelled as data;
#   suggestions can never change the step's tool, server or risk; never auto-retry.
# TESTS: test for explain with a mocked LLM (valid JSON; invalid JSON -> fallback); redaction of
#   "api_key" in inputs; suggestion with an extra tool field is rejected. (Add
#   tests/unit/test_debugger.py in M7.)
# REFERENCES: openai-python "chat.completions.create"; OWASP "LLM01 Prompt Injection",
#   "LLM02 Sensitive Information Disclosure".
# =====================================================================================
"""Debugger: failed step -> explanation + suggested fix (never auto-applied)."""

from __future__ import annotations

from openai import AsyncOpenAI
from pydantic import BaseModel

from app.mcp.tool_registry import ToolInfo
from app.workflow.models import Step, StepRun


class DebugExplanation(BaseModel):
    """Explanation shown in ErrorDebugPanel. TODO(M7): declare fields listed in the header."""


class Debugger:
    """Explains failed steps with an OpenAI-compatible LLM."""

    def __init__(self, client: AsyncOpenAI, model: str, prompt_version: str) -> None:
        """Store dependencies."""
        raise NotImplementedError("Milestone M7")

    async def explain(
        self, step: Step, step_run: StepRun, tool: ToolInfo | None
    ) -> DebugExplanation:
        """Explain why a step failed and suggest new arguments."""
        raise NotImplementedError("Milestone M7")

    def validate_suggestion(self, suggested: dict[str, object], tool: ToolInfo) -> list[str]:
        """Return problems found when checking suggested arguments against the tool schema."""
        raise NotImplementedError("Milestone M7")


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Debugger: failed step -> explanation + suggested fix (never auto-applied)."""
#
# from __future__ import annotations
#
# import json
# from enum import Enum
# from typing import Any
#
# from openai import AsyncOpenAI
# from pydantic import BaseModel, Field
#
# from app.llm.client import with_backoff
# from app.llm.prompts import get_prompt, render
# from app.mcp.tool_registry import ToolInfo, check_arguments
# from app.workflow.models import Step, StepRun
#
# SECRET_WORDS = ("key", "token", "secret", "password", "authorization")
# MAX_BLOCK_CHARS = 4000
#
#
# class ErrorCategory(str, Enum):
#     """Rough taxonomy so the UI can show a badge and the user knows what to do."""
#
#     user_input = "user_input"
#     tool_error = "tool_error"
#     transient = "transient"
#     config = "config"
#     unknown = "unknown"
#
#
# class DebugExplanation(BaseModel):
#     """Explanation shown in ErrorDebugPanel."""
#
#     summary: str
#     likely_cause: str
#     category: ErrorCategory = ErrorCategory.unknown
#     suggested_arguments: dict[str, Any] | None = None
#     retry_recommended: bool = False
#     confidence: float = Field(default=0.0, ge=0, le=1)
#
#
# FALLBACK = DebugExplanation(
#     summary="The AI could not produce an explanation for this error.",
#     likely_cause="Unknown - read the raw error above.",
# )
#
#
# def redact(value: Any) -> Any:
#     """Replace values of secret-looking keys with '***' (before sending to the LLM)."""
#     if isinstance(value, dict):
#         return {
#             k: "***" if any(w in k.lower() for w in SECRET_WORDS) else redact(v)
#             for k, v in value.items()
#         }
#     if isinstance(value, list):
#         return [redact(v) for v in value]
#     return value
#
#
# def _block(tag: str, value: Any) -> str:
#     """Wrap untrusted data in <tag>...</tag>, truncated."""
#     text = value if isinstance(value, str) else json.dumps(value, default=str)
#     return f"<{tag}>\n{text[:MAX_BLOCK_CHARS]}\n</{tag}>"
#
#
# class Debugger:
#     """Explains failed steps with an OpenAI-compatible LLM."""
#
#     def __init__(self, client: AsyncOpenAI, model: str, prompt_version: str) -> None:
#         """Store dependencies."""
#         self.client = client
#         self.model = model
#         self.prompt_version = prompt_version
#
#     # explain: like the planner, but simpler: one try + one repair, then a FALLBACK
#     # explanation. A debugging helper should never itself crash the UI.
#     async def explain(
#         self, step: Step, step_run: StepRun, tool: ToolInfo | None
#     ) -> DebugExplanation:
#         """Explain why a step failed and suggest new arguments."""
#         system = render(
#             get_prompt("debugger", self.prompt_version),
#             schema=json.dumps(DebugExplanation.model_json_schema()),
#         )
#         user = "\n".join(
#             [
#                 _block("step", {"id": step.id, "server": step.server, "tool": step.tool}),
#                 _block("tool_schema", tool.input_schema if tool else {}),
#                 _block("error", step_run.error or ""),
#                 _block("input", redact(step_run.input)),
#                 _block("output_excerpt", redact(step_run.output)),
#             ]
#         )
#         messages: list[dict[str, str]] = [
#             {"role": "system", "content": system},
#             {"role": "user", "content": user},
#         ]
#         for _ in range(2):
#             raw = await self._complete(messages)
#             try:
#                 return DebugExplanation.model_validate_json(raw)
#             except ValueError as exc:
#                 messages += [
#                     {"role": "assistant", "content": raw},
#                     {"role": "user", "content": f"Invalid JSON: {exc}. JSON only."},
#                 ]
#         return FALLBACK
#
#     async def _complete(self, messages: list[dict[str, str]]) -> str:
#         """One chat completion call."""
#         response = await with_backoff(
#             lambda: self.client.chat.completions.create(  # type: ignore[call-overload]
#                 model=self.model,
#                 messages=messages,
#                 temperature=0,
#                 response_format={"type": "json_object"},
#             )
#         )
#         return response.choices[0].message.content or ""
#
#     # validate_suggestion: suggestions are checked against the SAME tool's schema. The
#     # suggestion only contains arguments, so it can never change tool, server or risk.
#     def validate_suggestion(self, suggested: dict[str, object], tool: ToolInfo) -> list[str]:
#         """Return problems found when checking suggested arguments against the tool schema."""
#         return check_arguments(tool.input_schema, dict(suggested))
