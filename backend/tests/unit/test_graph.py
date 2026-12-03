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


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Tests for app.workflow.graph."""
#
# import pytest
#
# from app.workflow.graph import (
#     GraphValidationError,
#     descendants,
#     find_cycle,
#     topological_layers,
#     validate_graph,
# )
# from app.workflow.models import Step, Workflow
# from tests.conftest import make_step
#
#
# def wf(*steps: Step) -> Workflow:
#     """Wrap steps in a Workflow (model-level checks only)."""
#     return Workflow(title="t", steps=list(steps))
#
#
# def diamond() -> list[Step]:
#     """a -> (b, c) -> d"""
#     return [
#         make_step("a"),
#         make_step("b", ["a"]),
#         make_step("c", ["a"]),
#         make_step("d", ["b", "c"]),
#     ]
#
#
# def test_linear_chain_has_one_step_per_layer() -> None:
#     steps = [make_step("a"), make_step("b", ["a"]), make_step("c", ["b"])]
#     assert topological_layers(steps) == [["a"], ["b"], ["c"]]
#
#
# def test_diamond_has_parallel_middle_layer() -> None:
#     assert topological_layers(diamond()) == [["a"], ["b", "c"], ["d"]]
#
#
# def test_cycle_is_detected_with_path() -> None:
#     steps = [make_step("a", ["b"]), make_step("b", ["a"])]
#     assert find_cycle(steps) == ["a", "b", "a"]
#     with pytest.raises(GraphValidationError, match="cycle"):
#         validate_graph(wf(*steps), max_steps=15)
#
#
# def test_unknown_dependency_is_reported() -> None:
#     with pytest.raises(GraphValidationError, match="ghost"):
#         validate_graph(wf(make_step("a", ["ghost"])), max_steps=15)
#
#
# def test_reference_to_non_ancestor_is_rejected() -> None:
#     b = make_step("b", arguments={"q": "{{steps.c.output}}"})
#     with pytest.raises(GraphValidationError, match="not one of its dependencies"):
#         validate_graph(wf(make_step("c"), b), max_steps=15)
#
#
# def test_max_steps_enforced() -> None:
#     steps = [make_step(f"s{i}") for i in range(16)]
#     with pytest.raises(GraphValidationError, match="too many steps"):
#         validate_graph(wf(*steps), max_steps=15)
#
#
# def test_descendants_of_failed_step() -> None:
#     assert descendants("b", diamond()) == {"d"}
#     assert descendants("a", diamond()) == {"b", "c", "d"}
