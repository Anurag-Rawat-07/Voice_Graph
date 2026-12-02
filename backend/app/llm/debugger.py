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
