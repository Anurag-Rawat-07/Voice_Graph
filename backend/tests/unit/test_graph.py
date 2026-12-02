# =====================================================================================
# backend/tests/unit/test_graph.py
# PURPOSE: DAG validation and layering are correct — the executor's ordering depends on them.
# MILESTONE: M3.
# LEARN FIRST: topological sort, cycle detection (ROADMAP M3).
# CONTENTS TO IMPLEMENT: the tests below; build Steps with a tiny helper make_step(id, deps).
# EDGE CASES & SAFETY: pure functions — no fakes needed.
# REFERENCES: Python docs "graphlib".
# =====================================================================================
"""Tests for app.workflow.graph."""

import pytest

from app.workflow.graph import (  # noqa: F401  (used once implemented)
    GraphValidationError,
    descendants,
    find_cycle,
    topological_layers,
    validate_graph,
)

pytestmark = pytest.mark.skip(reason="TODO(M3): implement app.workflow.graph")


def test_linear_chain_has_one_step_per_layer() -> None:
    """a -> b -> c gives [[a], [b], [c]]."""


def test_diamond_has_parallel_middle_layer() -> None:
    """a -> (b, c) -> d gives [[a], [b, c], [d]] (sorted inside the layer)."""


def test_cycle_is_detected_with_path() -> None:
    """a -> b -> a: find_cycle returns ['a', 'b', 'a']; validate_graph raises."""


def test_unknown_dependency_is_reported() -> None:
    """depends_on ['ghost'] -> GraphValidationError mentioning 'ghost'."""


def test_reference_to_non_ancestor_is_rejected() -> None:
    """{{steps.c.output}} used in b where c is not an ancestor of b -> error."""


def test_max_steps_enforced() -> None:
    """16 steps with max_steps=15 -> error."""


def test_descendants_of_failed_step() -> None:
    """In the diamond, descendants('b') == {'d'}."""
