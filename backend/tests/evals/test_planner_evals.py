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
