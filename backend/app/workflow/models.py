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


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Workflow data model (pydantic + SQLModel)."""
#
# # NOTE: no `from __future__ import annotations` in this file. SQLModel inspects the real
# # annotation objects at class-creation time to build table columns; postponed (string)
# # annotations can confuse it.
# import uuid
# from datetime import datetime, timezone
# from enum import Enum
# from typing import Any, Literal
#
# from pydantic import BaseModel, Field, field_validator, model_validator
# from sqlalchemy import JSON, Column
# from sqlmodel import Field as SQLField
# from sqlmodel import SQLModel
#
# MAX_STEPS_HARD_LIMIT = 50  # absolute ceiling; the configurable MAX_STEPS is checked in graph.py
#
#
# def utc_now() -> datetime:
#     """Timezone-aware 'now' in UTC (never use naive datetime.now())."""
#     return datetime.now(timezone.utc)
#
#
# def new_id() -> str:
#     """Server-generated id: a random uuid4 as 32 hex characters."""
#     return uuid.uuid4().hex
#
#
# class RiskLevel(str, Enum):
#     """How dangerous a tool call is. write/destructive always require approval."""
#
#     read = "read"
#     write = "write"
#     destructive = "destructive"
#
#
# class StepStatus(str, Enum):
#     """Lifecycle of one step within a run (see docs/ARCHITECTURE.md section 3)."""
#
#     pending = "pending"
#     running = "running"
#     succeeded = "succeeded"
#     failed = "failed"
#     awaiting_approval = "awaiting_approval"
#     skipped = "skipped"
#
#
# class RunStatus(str, Enum):
#     """Lifecycle of a whole run."""
#
#     pending = "pending"
#     running = "running"
#     succeeded = "succeeded"
#     failed = "failed"
#     cancelled = "cancelled"
#
#
# TERMINAL_RUN_STATUSES = {RunStatus.succeeded, RunStatus.failed, RunStatus.cancelled}
#
#
# class EventType(str, Enum):
#     """Kinds of events persisted and streamed over WebSocket."""
#
#     run_started = "run_started"
#     run_finished = "run_finished"
#     step_status = "step_status"
#     step_log = "step_log"
#     approval_requested = "approval_requested"
#     approval_decided = "approval_decided"
#
#
# # ----------------------------------------------------------------------------------------
# # Pydantic models: what the planner produces and the API sends/receives.
# # Field(...) constraints are checked automatically whenever a model is created.
# # ----------------------------------------------------------------------------------------
# class RetryPolicy(BaseModel):
#     """Per-step retry settings."""
#
#     max_attempts: int = Field(default=1, ge=1, le=5)
#     backoff_s: float = Field(default=1.0, ge=0, le=30)
#     retry_on: list[Literal["timeout", "transient"]] = ["timeout", "transient"]
#
#
# class Step(BaseModel):
#     """One tool call in a workflow."""
#
#     id: str = Field(pattern=r"^[a-z][a-z0-9_]{0,39}$")
#     name: str = Field(min_length=1, max_length=80)
#     tool: str
#     server: str
#     arguments: dict[str, Any] = {}
#     depends_on: list[str] = []
#     risk: RiskLevel = RiskLevel.read
#     requires_approval: bool = False
#     retry_policy: RetryPolicy = RetryPolicy()
#     timeout_s: int = Field(default=30, ge=1, le=300)
#
#     # model_validator(mode="after") runs once all fields are parsed: a good place for
#     # rules that involve more than one field.
#     @model_validator(mode="after")
#     def no_self_dependency(self) -> "Step":
#         """A step cannot depend on itself."""
#         if self.id in self.depends_on:
#             raise ValueError(f"step {self.id} depends on itself")
#         return self
#
#
# class Workflow(BaseModel):
#     """A planned graph of steps."""
#
#     id: str = Field(default_factory=new_id)
#     title: str = Field(min_length=1, max_length=120)
#     transcript: str = ""
#     steps: list[Step] = Field(min_length=1, max_length=MAX_STEPS_HARD_LIMIT)
#     created_at: datetime = Field(default_factory=utc_now)
#
#     @field_validator("steps")
#     @classmethod
#     def unique_step_ids(cls, steps: list[Step]) -> list[Step]:
#         """Step ids must be unique inside one workflow."""
#         ids = [s.id for s in steps]
#         duplicates = sorted({i for i in ids if ids.count(i) > 1})
#         if duplicates:
#             raise ValueError(f"duplicate step ids: {duplicates}")
#         return steps
#
#     def step(self, step_id: str) -> Step | None:
#         """Find a step by id (None if absent)."""
#         return next((s for s in self.steps if s.id == step_id), None)
#
#
# # ----------------------------------------------------------------------------------------
# # SQLModel tables (table=True): one class = one SQLite table AND a pydantic model.
# # JSON-ish fields use sa_column=Column(JSON) so SQLAlchemy stores dicts/lists as text.
# # SQLite does not keep timezone info: datetimes read back are naive but represent UTC.
# # ----------------------------------------------------------------------------------------
# class WorkflowRecord(SQLModel, table=True):
#     """Stored workflow. The steps list is kept as JSON (we never query inside it)."""
#
#     id: str = SQLField(primary_key=True)
#     title: str
#     transcript: str
#     steps_json: list[dict[str, Any]] = SQLField(sa_column=Column(JSON, nullable=False))
#     created_at: datetime
#     saved: bool = False
#     schedule: str | None = None
#
#
# class Run(SQLModel, table=True):
#     """One execution of a workflow."""
#
#     id: str = SQLField(default_factory=new_id, primary_key=True)
#     workflow_id: str = SQLField(index=True)
#     status: RunStatus = RunStatus.pending
#     trigger: str = "manual"  # "manual" | "schedule"
#     started_at: datetime = SQLField(default_factory=utc_now)
#     finished_at: datetime | None = None
#
#
# class StepRun(SQLModel, table=True):
#     """One attempt at one step in a run (a retry creates a new row with attempt + 1)."""
#
#     id: int | None = SQLField(default=None, primary_key=True)
#     run_id: str = SQLField(index=True)
#     step_id: str
#     status: StepStatus = StepStatus.pending
#     attempt: int = 1
#     input: dict[str, Any] = SQLField(default_factory=dict, sa_column=Column(JSON))
#     output: Any = SQLField(default=None, sa_column=Column(JSON))
#     error: str | None = None
#     duration_ms: int | None = None
#
#
# class Event(SQLModel, table=True):
#     """A persisted, streamable state change. `seq` orders events and is the replay cursor."""
#
#     seq: int | None = SQLField(default=None, primary_key=True)
#     run_id: str = SQLField(index=True)
#     step_id: str | None = None
#     type: EventType
#     payload: dict[str, Any] = SQLField(default_factory=dict, sa_column=Column(JSON))
#     ts: datetime = SQLField(default_factory=utc_now)
