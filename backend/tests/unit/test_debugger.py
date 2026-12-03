# =====================================================================================
# backend/tests/unit/test_debugger.py
# PURPOSE: unit tests for app.llm.debugger (mocked LLM).
# MILESTONE: M7.
# LEARN FIRST: see the module under test.
# CONTENTS TO IMPLEMENT: the tests in the reference block below.
# EDGE CASES & SAFETY: no network, no real providers (fakes from conftest.py).
# TESTS: this IS the test module.
# REFERENCES: pytest docs "Fixtures"; pytest-asyncio docs.
# =====================================================================================
"""Tests for app.llm.debugger."""

# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Tests for app.llm.debugger."""
#
# import json
#
# from app.llm.debugger import FALLBACK, Debugger, ErrorCategory, redact
# from app.mcp.tool_registry import ToolInfo
# from app.workflow.models import RiskLevel, StepRun
# from tests.conftest import FakeLLM, make_step
#
# TOOL = ToolInfo(
#     server="notes",
#     name="delete_note",
#     risk=RiskLevel.destructive,
#     requires_approval=True,
#     input_schema={"properties": {"note_id": {"type": "integer"}}, "required": ["note_id"]},
# )
# FAILED = StepRun(run_id="r", step_id="d", error="note 9 not found", input={"note_id": 9})
#
#
# async def test_valid_json_explanation() -> None:
#     answer = {
#         "summary": "Note 9 does not exist",
#         "likely_cause": "wrong id",
#         "category": "user_input",
#         "suggested_arguments": {"note_id": 3},
#         "retry_recommended": True,
#         "confidence": 0.8,
#     }
#     dbg = Debugger(FakeLLM([json.dumps(answer)]), "m", "v1")
#     result = await dbg.explain(make_step("d", tool="delete_note"), FAILED, TOOL)
#     assert result.category == ErrorCategory.user_input
#
#
# async def test_invalid_json_falls_back() -> None:
#     dbg = Debugger(FakeLLM(["oops", "still oops"]), "m", "v1")
#     assert await dbg.explain(make_step("d"), FAILED, TOOL) == FALLBACK
#
#
# def test_redaction_of_secret_keys() -> None:
#     assert redact({"api_key": "abc", "nested": [{"token": "x", "ok": 1}]}) == {
#         "api_key": "***",
#         "nested": [{"token": "***", "ok": 1}],
#     }
#
#
# def test_suggestion_checked_against_schema() -> None:
#     dbg = Debugger(FakeLLM([]), "m", "v1")
#     assert dbg.validate_suggestion({"note_id": "three"}, TOOL) == [
#         "argument 'note_id' should be integer"
#     ]
