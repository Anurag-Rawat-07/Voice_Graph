# =====================================================================================
# PURPOSE: the workflow domain: data model, graph validation, templating, execution, approvals,
#   events and scheduling. No HTTP here — routes call into this package.
# MILESTONE: M3 (models, graph), M5 (templating, executor, approvals, events), M8 (scheduler).
# LEARN FIRST: DAGs, asyncio concurrency, event sourcing (ROADMAP M3, M5).
# CONTENTS TO IMPLEMENT: nothing here.
# EDGE CASES & SAFETY: see executor.py and approvals.py — the heart of the safety model.
# TESTS: tests/unit/test_graph.py, test_templating.py, test_executor.py, test_approvals.py.
# REFERENCES: see submodules.
# =====================================================================================
"""Workflow domain: models, graph, execution."""
