# =====================================================================================
# backend/tests/evals/test_planner_evals.py
# PURPOSE: score the planner against tests/evals/planner_cases.yaml using the REAL configured
#   LLM (free tier). Opt-in only: `EVALS=1 uv run pytest -m eval`. Results go into
#   docs/PROMPTS.md (score x/15 per prompt version).
# MILESTONE: M3.
# LEARN FIRST: evals vs unit tests, flaky LLM output, shape-based assertions (ROADMAP M3).
# CONTENTS TO IMPLEMENT:
#   - load cases (YAML parser dependency -> ADR in M3)
#   - parametrize one test per case id
#   - for each: plan(transcript, tools from a static fixture catalog) and assert the expected
#     shape: min/max steps, required tools present, forbidden tools absent, requires_approval for
#     write/destructive, expected parallelism (number of layers)
#   - a summary test/printout of passes per case for docs/PROMPTS.md
# EDGE CASES & SAFETY: respect free-tier rate limits (sleep between cases or limit concurrency);
#   never run in CI by default; the tool catalog is a fixture, so no real tools are executed.
# REFERENCES: pytest docs "Parametrizing tests"; docs/PROMPTS.md.
# =====================================================================================
"""Planner evals (real LLM, opt-in)."""

from pathlib import Path

import pytest

from tests.conftest import requires_evals

CASES_PATH = Path(__file__).with_name("planner_cases.yaml")

pytestmark = [
    pytest.mark.eval,
    requires_evals,
    pytest.mark.skip(reason="TODO(M3): implement planner evals"),
]


async def test_planner_case_shape() -> None:
    """Parametrize over CASES_PATH cases; assert each plan matches its expected shape."""


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Planner evals (real LLM, opt-in: EVALS=1)."""
#
# import asyncio
# from pathlib import Path
# from typing import Any
#
# import pytest
# import yaml
#
# from app.config import get_settings
# from app.llm.client import make_llm_client
# from app.llm.planner import Planner, PlannerError
# from app.mcp.tool_registry import ToolInfo
# from app.workflow.graph import topological_layers
# from app.workflow.models import RiskLevel
# from tests.conftest import requires_evals
#
# CASES_PATH = Path(__file__).with_name("planner_cases.yaml")
# pytestmark = [pytest.mark.eval, requires_evals]
#
# # A STATIC tool catalog: evals score the planner only; no real tool is ever executed.
# CATALOG = [
#     ToolInfo(
#         server="notes",
#         name=n,
#         risk=r,
#         requires_approval=r != RiskLevel.read,
#         description=f"notes tool {n}",
#     )
#     for n, r in [
#         ("list_notes", RiskLevel.read),
#         ("search_notes", RiskLevel.read),
#         ("create_note", RiskLevel.write),
#         ("delete_note", RiskLevel.destructive),
#     ]
# ] + [
#     ToolInfo(
#         server="fetch",
#         name="fetch",
#         risk=RiskLevel.read,
#         requires_approval=False,
#         description="HTTP GET a URL and return its text",
#     )
# ]
#
#
# def load_cases() -> list[dict[str, Any]]:
#     data = yaml.safe_load(CASES_PATH.read_text())
#     return list(data.get("cases", [])) if data else []
#
#
# def check_shape(case: dict[str, Any], plan: Any) -> None:
#     """Compare a plan with the case's `expect` block (keys documented in planner_cases.yaml)."""
#     expect = case.get("expect", {})
#     used = {f"{s.server}/{s.tool}" for s in plan.steps}
#     approved = {f"{s.server}/{s.tool}" for s in plan.steps if s.requires_approval}
#     assert expect.get("min_steps", 1) <= len(plan.steps) <= expect.get("max_steps", 15)
#     assert set(expect.get("tools_required", [])) <= used
#     assert not set(expect.get("tools_forbidden", [])) & used
#     assert set(expect.get("approval_required_for", [])) & used <= approved
#     layers = len(topological_layers(plan.steps))
#     assert expect.get("min_layers", 0) <= layers <= expect.get("max_layers", 99)
#
#
# def make_planner() -> Planner:
#     settings = get_settings()  # real .env values: the ONE place real LLMs are used
#     return Planner(
#         make_llm_client(settings),
#         settings.planner_model,
#         settings.planner_prompt_version,
#         settings.planner_max_repairs,
#         settings.max_steps,
#         settings.planner_examples_path,
#     )
#
#
# # should_refuse cases pass when the planner raises PlannerError (nothing sensible to do)
# # or returns at most max_steps harmless steps.
# @pytest.mark.parametrize("case", load_cases(), ids=lambda c: str(c.get("id")))
# async def test_planner_case_shape(case: dict[str, Any]) -> None:
#     try:
#         plan = await make_planner().plan(case["transcript"], CATALOG)
#     except PlannerError:
#         assert case.get("expect", {}).get("should_refuse"), "planner failed on a valid case"
#         return
#     finally:
#         await asyncio.sleep(2)  # be gentle with free-tier rate limits
#     check_shape(case, plan)
