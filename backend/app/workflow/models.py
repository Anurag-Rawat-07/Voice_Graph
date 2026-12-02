# =====================================================================================
# backend/app/workflow/models.py
# PURPOSE: the data model shared by the planner, executor, API and database: Workflow, Step,
#   Run, StepRun, Event, plus their status/risk enums. The frontend mirrors these in
#   frontend/src/lib/types.ts — keep them in sync.
# MILESTONE: M3 (pydantic API models: Workflow, Step, RetryPolicy), M5 (SQLModel tables: Run,
#   StepRun, Event, persisted Workflow).
# LEARN FIRST: pydantic v2 models and validators, SQLModel table vs non-table models, JSON
#   columns in SQLite, UTC datetimes (ROADMAP M3, M5).
#
# CONTENTS TO IMPLEMENT:
#   Enums (declared below): RiskLevel, StepStatus, RunStatus, EventType.
#   class RetryPolicy(BaseModel): max_attempts: int = 1 (1..5); backoff_s: float = 1.0;
#       retry_on: list[Literal["timeout", "transient"]] = ["timeout", "transient"]
#   class Step(BaseModel):
#       id: str (pattern ^[a-z][a-z0-9_]{0,39}$); name: str (<= 80 chars); tool: str;
#       server: str; arguments: dict[str, Any] (values may contain "{{steps.<id>.output...}}");
#       depends_on: list[str] = []; risk: RiskLevel = read; requires_approval: bool = False;
#       retry_policy: RetryPolicy = RetryPolicy(); timeout_s: int = 30 (1..300)
#       validator: id not in depends_on.
#   class Workflow(BaseModel):
#       id: str (uuid4 hex); title: str; transcript: str; steps: list[Step] (1..MAX_STEPS);
#       created_at: datetime (UTC)   validator: unique step ids.
#       (graph-level rules — cycles, unknown depends_on — live in graph.py)
#   SQLModel tables (M5), JSON stored as TEXT/JSON column:
#     WorkflowRecord(table=True): id PK, title, transcript, steps_json, created_at, saved: bool,
#         schedule: str | None
#     Run(table=True): id PK, workflow_id FK, status: RunStatus, started_at, finished_at | None,
#         trigger: "manual"|"schedule"
#     StepRun(table=True): id PK, run_id FK (index), step_id, status: StepStatus, attempt: int,
#         input: JSON, output: JSON | None, error: str | None, duration_ms: int | None
#     Event(table=True): seq PK autoincrement (ordering + replay cursor), run_id (index),
#         step_id | None, type: EventType, payload: JSON, ts: datetime (UTC)
#
# EDGE CASES & SAFETY: all datetimes timezone-aware UTC; arguments/outputs are untrusted JSON —
#   size-limit before storing (e.g. 256 KB, store truncated + flag); never store secrets in
#   arguments (warn in UI); the client cannot set risk/requires_approval (recomputed server-side).
# TESTS: test_graph.py (models used as inputs), test_planner.py (planner_examples.yaml validates
#   against Workflow), repository tests (M5).
# REFERENCES: Pydantic docs "Models", "Validators", "Fields"; SQLModel docs "Create a Table with
#   SQLModel", "Relationship Attributes"; SQLAlchemy docs "JSON type".
# =====================================================================================
"""Workflow data model (pydantic + SQLModel)."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel


class RiskLevel(str, Enum):
    """How dangerous a tool call is. write/destructive always require approval."""

    read = "read"
    write = "write"
    destructive = "destructive"


class StepStatus(str, Enum):
    """Lifecycle of one step within a run (see docs/ARCHITECTURE.md §3)."""

    pending = "pending"
    running = "running"
    succeeded = "succeeded"
    failed = "failed"
    awaiting_approval = "awaiting_approval"
    skipped = "skipped"


class RunStatus(str, Enum):
    """Lifecycle of a whole run."""

    pending = "pending"
    running = "running"
    succeeded = "succeeded"
    failed = "failed"
    cancelled = "cancelled"


class EventType(str, Enum):
    """Kinds of events persisted and streamed over WebSocket."""

    run_started = "run_started"
    run_finished = "run_finished"
    step_status = "step_status"
    step_log = "step_log"
    approval_requested = "approval_requested"
    approval_decided = "approval_decided"


class RetryPolicy(BaseModel):
    """Per-step retry settings. TODO(M3): max_attempts, backoff_s, retry_on."""


class Step(BaseModel):
    """One tool call in a workflow. TODO(M3): declare fields listed in the header."""


class Workflow(BaseModel):
    """A planned graph of steps. TODO(M3): id, title, transcript, steps, created_at."""


class Run(BaseModel):
    """One execution of a workflow. TODO(M5): convert to SQLModel table with fields."""


class StepRun(BaseModel):
    """One attempt at one step in a run. TODO(M5): convert to SQLModel table with fields."""


class Event(BaseModel):
    """A persisted, streamable state change. TODO(M5): convert to SQLModel table."""
