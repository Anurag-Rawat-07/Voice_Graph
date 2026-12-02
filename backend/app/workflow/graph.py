# =====================================================================================
# backend/app/workflow/graph.py
# PURPOSE: graph-level validation of a Workflow and computation of execution order: detect
#   unknown dependencies, cycles, template references to non-ancestors, too many steps, and
#   group steps into topological "layers" that can run in parallel.
# MILESTONE: M3.
# LEARN FIRST: directed acyclic graphs, Kahn's algorithm, DFS cycle detection with colours,
#   transitive dependants (ROADMAP M3).
#
# CONTENTS TO IMPLEMENT:
#   class GraphValidationError(Exception): problems: list[str]  (all problems, not just first)
#   def validate_graph(workflow: Workflow, max_steps: int) -> None
#       collect problems: step count > max_steps; duplicate ids; depends_on unknown id;
#       self-dependency; cycle (report the cycle path); a {{steps.X.output}} reference where X
#       is not an ancestor (must be in transitive depends_on); raise if any.
#       (Tool allowlist checks happen in tool_registry, called by the route/planner.)
#   def find_cycle(steps: list[Step]) -> list[str] | None
#       DFS with WHITE/GREY/BLACK; return e.g. ["a", "b", "a"] or None.
#   def topological_layers(steps: list[Step]) -> list[list[str]]
#       Kahn's algorithm by levels: layer 0 = no deps; next layer = steps whose deps are all in
#       previous layers. Sort ids inside a layer for deterministic output.
#   def ancestors(step_id: str, steps: list[Step]) -> set[str]
#   def descendants(step_id: str, steps: list[Step]) -> set[str]
#       used by the executor to mark dependants `skipped` when a step fails.
#
# EDGE CASES & SAFETY: empty workflow -> error; deep chains are fine (iterative, not recursive,
#   to avoid recursion limits); pure functions — no I/O, easy to test.
# TESTS: tests/unit/test_graph.py — linear chain layers; diamond (a -> b,c -> d) gives
#   [[a],[b,c],[d]]; cycle detected with path; unknown dep; reference to non-ancestor; 16 steps
#   rejected when max is 15; descendants of a failed step.
# REFERENCES: Python docs "graphlib.TopologicalSorter" (compare with your own implementation);
#   Wikipedia "Topological sorting" (Kahn's algorithm).
# =====================================================================================
"""DAG validation and topological layering."""

from __future__ import annotations

from app.workflow.models import Step, Workflow


class GraphValidationError(Exception):
    """The workflow graph is invalid. TODO(M3): carry problems: list[str]."""


def validate_graph(workflow: Workflow, max_steps: int) -> None:
    """Raise GraphValidationError listing every structural problem."""
    raise NotImplementedError("Milestone M3")


def find_cycle(steps: list[Step]) -> list[str] | None:
    """Return one cycle as a list of step ids, or None if the graph is acyclic."""
    raise NotImplementedError("Milestone M3")


def topological_layers(steps: list[Step]) -> list[list[str]]:
    """Group step ids into layers; each layer only depends on earlier layers."""
    raise NotImplementedError("Milestone M3")


def ancestors(step_id: str, steps: list[Step]) -> set[str]:
    """All steps that step_id transitively depends on."""
    raise NotImplementedError("Milestone M3")


def descendants(step_id: str, steps: list[Step]) -> set[str]:
    """All steps that transitively depend on step_id."""
    raise NotImplementedError("Milestone M3")
