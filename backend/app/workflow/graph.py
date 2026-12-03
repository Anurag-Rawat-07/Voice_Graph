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


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """DAG validation and topological layering."""
#
# from __future__ import annotations
#
# from app.workflow.models import Step, Workflow
# from app.workflow.templating import find_references
#
#
# class GraphValidationError(Exception):
#     """The workflow graph is invalid; `problems` lists EVERY problem found."""
#
#     def __init__(self, problems: list[str]) -> None:
#         """Join all problems into one readable message."""
#         super().__init__("; ".join(problems))
#         self.problems = problems
#
#
# def _deps_map(steps: list[Step]) -> dict[str, list[str]]:
#     """step id -> ids it depends on (unknown ids filtered out)."""
#     known = {s.id for s in steps}
#     return {s.id: [d for d in s.depends_on if d in known] for s in steps}
#
#
# # validate_graph: collect ALL problems before raising, so the planner's repair prompt
# # (and the user) can fix everything in one go instead of one error at a time.
# def validate_graph(workflow: Workflow, max_steps: int) -> None:
#     """Raise GraphValidationError listing every structural problem."""
#     steps = workflow.steps
#     problems: list[str] = []
#     if not steps:
#         problems.append("workflow has no steps")
#     if len(steps) > max_steps:
#         problems.append(f"too many steps: {len(steps)} > {max_steps}")
#     ids = [s.id for s in steps]
#     problems += [f"duplicate step id '{i}'" for i in sorted({i for i in ids if ids.count(i) > 1})]
#     for step in steps:
#         problems += [
#             f"step '{step.id}' depends on unknown step '{d}'"
#             for d in step.depends_on
#             if d not in ids
#         ]
#     cycle = find_cycle(steps)
#     if cycle:
#         problems.append("cycle: " + " -> ".join(cycle))
#     else:  # ancestors() is only meaningful on an acyclic graph
#         for step in steps:
#             allowed = ancestors(step.id, steps)
#             problems += [
#                 f"step '{step.id}' uses output of '{ref}' which is not one of its dependencies"
#                 for ref in sorted(find_references(step.arguments) - allowed)
#             ]
#     if problems:
#         raise GraphValidationError(problems)
#
#
# # find_cycle: iterative depth-first search with three colours.
# #   WHITE = not visited, GREY = on the current path, BLACK = fully explored.
# # Reaching a GREY node again means we walked in a circle -> that is a cycle.
# # Iterative (explicit stack) instead of recursive: no recursion-limit surprises.
# def find_cycle(steps: list[Step]) -> list[str] | None:
#     """Return one cycle as a list of step ids, or None if the graph is acyclic."""
#     deps = _deps_map(steps)
#     color = dict.fromkeys(deps, "white")
#     for start in sorted(deps):
#         if color[start] != "white":
#             continue
#         path: list[str] = [start]
#         stack = [iter(deps[start])]
#         color[start] = "grey"
#         while stack:
#             nxt = next(stack[-1], None)
#             if nxt is None:  # finished this node
#                 color[path.pop()] = "black"
#                 stack.pop()
#             elif color[nxt] == "grey":  # back edge -> cycle
#                 return [*path[path.index(nxt) :], nxt]
#             elif color[nxt] == "white":
#                 color[nxt] = "grey"
#                 path.append(nxt)
#                 stack.append(iter(deps[nxt]))
#     return None
#
#
# # topological_layers: Kahn's algorithm, level by level.
# # Layer 0 = steps with no dependencies; layer N = steps whose deps are all in earlier
# # layers. Steps in the same layer are independent -> the executor runs them in parallel.
# def topological_layers(steps: list[Step]) -> list[list[str]]:
#     """Group step ids into layers; each layer only depends on earlier layers."""
#     remaining = _deps_map(steps)
#     done: set[str] = set()
#     layers: list[list[str]] = []
#     while remaining:
#         layer = sorted(sid for sid, deps in remaining.items() if set(deps) <= done)
#         if not layer:
#             raise GraphValidationError(["cycle detected while layering"])
#         layers.append(layer)
#         done.update(layer)
#         for sid in layer:
#             del remaining[sid]
#     return layers
#
#
# def _reachable(start: str, edges: dict[str, list[str]]) -> set[str]:
#     """All nodes reachable from start by following edges (start excluded)."""
#     seen: set[str] = set()
#     todo = list(edges.get(start, []))
#     while todo:
#         node = todo.pop()
#         if node not in seen:
#             seen.add(node)
#             todo.extend(edges.get(node, []))
#     return seen
#
#
# def ancestors(step_id: str, steps: list[Step]) -> set[str]:
#     """All steps that step_id transitively depends on."""
#     return _reachable(step_id, _deps_map(steps))
#
#
# # descendants: reverse the edges (dependency -> dependants) and walk them. The executor
# # uses this to mark everything downstream of a failed step as "skipped".
# def descendants(step_id: str, steps: list[Step]) -> set[str]:
#     """All steps that transitively depend on step_id."""
#     reverse: dict[str, list[str]] = {s.id: [] for s in steps}
#     for sid, deps in _deps_map(steps).items():
#         for dep in deps:
#             reverse[dep].append(sid)
#     return _reachable(step_id, reverse)
