# =====================================================================================
# backend/app/workflow/executor.py
# PURPOSE: run a Workflow as a DAG: layer by layer, steps inside a layer in parallel, with
#   per-step timeouts, retries, approval gates, failure propagation, cancellation and an Event
#   for every state change.
# MILESTONE: M5 (run, cancel), M7 (retry_step). Changes need owner approval (CLAUDE.md).
# LEARN FIRST: asyncio.TaskGroup vs gather, Semaphore, wait_for, CancelledError handling,
#   try/finally for cleanup, idempotency, failure propagation in DAGs (ROADMAP M5).
#
# CONTENTS TO IMPLEMENT:
#   class Executor:
#     __init__(registry: ToolRegistry, gateway: GatewayClient, events: EventBus,
#              approvals: ApprovalGate, repo: RunRepository, max_parallel: int,
#              max_run_seconds: int)
#     async run(workflow: Workflow, run_id: str) -> RunStatus
#       bind_run_context(run_id); emit run_started; layers = topological_layers(steps)
#       outputs: dict[str, Any] = {}; failed: set[str] = set()
#       wrap everything in asyncio.timeout(max_run_seconds) (py3.11+; wait_for on 3.10)
#       for layer in layers:
#           runnable = [s for s in layer if not (ancestors(s) & failed)]
#           mark the others skipped (emit events)
#           async with TaskGroup: for each runnable -> _run_step(...) guarded by semaphore
#           (catch per-step exceptions INSIDE _run_step so one failure doesn't cancel siblings)
#       final status: succeeded if no failures, else failed; cancelled on CancelledError
#       emit run_finished; persist; return status
#     async _run_step(run_id, step, outputs) -> None
#       1. tool = registry.get(step.server, step.tool)   (ToolNotAllowedError -> failed)
#       2. args = resolve_arguments(step.arguments, outputs)  (TemplateError -> failed)
#       3. problems = registry.validate_arguments(tool, args) -> failed if any
#       4. if registry.effective_requires_approval(step):
#              emit awaiting_approval; decision = await approvals.wait(run_id, step.id)
#              rejected/timeout -> skipped (with reason)
#       5. for attempt in 1..retry_policy.max_attempts:
#              emit running(attempt); t0; result = await gateway.call_tool(name, args,
#              timeout_s=step.timeout_s); on success store StepRun(output, duration_ms) ->
#              succeeded; outputs[step.id] = result.content; return
#              on timeout/transient and attempts left: sleep(backoff * 2**(attempt-1)) [only if
#              tool.risk == read OR the error proves nothing was executed — never blindly
#              repeat a write]; else failed with error message
#     async cancel(run_id: str) -> None
#       cancel the run's task; pending approvals resolve as rejected; running steps get
#       CancelledError -> marked skipped/failed("cancelled"); emit events; idempotent.
#     async retry_step(run_id: str, step_id: str, arguments: dict[str, Any] | None) -> None (M7)
#       only for failed steps; new StepRun attempt with (edited) arguments; re-validates and
#       re-applies the approval gate; on success continue with the skipped descendants.
#
# EDGE CASES & SAFETY: the approval check uses the registry's risk, never the planner's flag
#   alone; tool output is stored as data and only flows into later steps via templating (one
#   pass); always emit a terminal event even on unexpected exceptions (finally); never swallow
#   CancelledError (re-raise after cleanup); bounded parallelism via semaphore.
# TESTS: tests/unit/test_executor.py with FakeGateway + in-memory repo — parallel layer really
#   runs concurrently (timing/ordering via asyncio.Event); retry succeeds on 2nd attempt;
#   timeout -> failed; failure marks descendants skipped but independent branch succeeds;
#   cancel mid-run; events emitted in order. tests/unit/test_approvals.py for the gate.
# REFERENCES: Python docs "asyncio — Task Groups", "asyncio.timeout", "Synchronization
#   Primitives (Semaphore, Event)", "Task Cancellation".
# =====================================================================================
"""Async DAG executor."""

from __future__ import annotations

from typing import Any

from app.db.repositories import RunRepository
from app.mcp.gateway_client import GatewayClient
from app.mcp.tool_registry import ToolRegistry
from app.workflow.approvals import ApprovalGate
from app.workflow.events import EventBus
from app.workflow.models import RunStatus, Step, Workflow


class Executor:
    """Runs workflows through MCP tools with parallelism, retries and approvals."""

    def __init__(
        self,
        registry: ToolRegistry,
        gateway: GatewayClient,
        events: EventBus,
        approvals: ApprovalGate,
        repo: RunRepository,
        max_parallel: int,
        max_run_seconds: int,
    ) -> None:
        """Store injected dependencies (fakes in tests)."""
        raise NotImplementedError("Milestone M5")

    async def run(self, workflow: Workflow, run_id: str) -> RunStatus:
        """Execute every layer of the DAG and return the final run status."""
        raise NotImplementedError("Milestone M5")

    async def _run_step(self, run_id: str, step: Step, outputs: dict[str, Any]) -> None:
        """Validate, gate, call and record one step (never raises for step failures)."""
        raise NotImplementedError("Milestone M5")

    async def cancel(self, run_id: str) -> None:
        """Cancel a run; idempotent."""
        raise NotImplementedError("Milestone M5")

    async def retry_step(self, run_id: str, step_id: str, arguments: dict[str, Any] | None) -> None:
        """Re-run one failed step (optionally with edited arguments), then its dependants."""
        raise NotImplementedError("Milestone M7")


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Async DAG executor."""
#
# from __future__ import annotations
#
# import asyncio
# import json
# import time
# from typing import Any
#
# from app.db.repositories import RunRepository
# from app.logging import bind_run_context, get_logger
# from app.mcp.gateway_client import GatewayClient, GatewayError, GatewayTimeoutError
# from app.mcp.tool_registry import ToolInfo, ToolNotAllowedError, ToolRegistry
# from app.workflow.approvals import ApprovalGate
# from app.workflow.events import EventBus
# from app.workflow.graph import ancestors, descendants, topological_layers
# from app.workflow.models import (
#     EventType,
#     RiskLevel,
#     RunStatus,
#     Step,
#     StepRun,
#     StepStatus,
#     Workflow,
# )
# from app.workflow.templating import TemplateError, resolve_arguments
#
# log = get_logger(__name__)
#
#
# class RetryNotAllowedError(Exception):
#     """retry_step() was called for a step that is not failed (or an unknown run)."""
#
#
# def _preview(value: Any, limit: int = 500) -> str:
#     """Short text version of an output for events/logs (full output is in StepRun)."""
#     text = value if isinstance(value, str) else json.dumps(value, default=str)
#     return text if len(text) <= limit else text[:limit] + "...(truncated)"
#
#
# # Big picture of a run:
# #   layers = topological_layers(steps)      e.g. [[a], [b, c], [d]]
# #   for each layer: run its steps IN PARALLEL (asyncio.gather), max N at once (Semaphore)
# #   a step whose ancestors did not all succeed is marked "skipped" instead of running
# #   every state change -> StepRun row in SQLite + Event on the bus (-> WebSocket)
# class Executor:
#     """Runs workflows through MCP tools with parallelism, retries and approvals."""
#
#     def __init__(
#         self,
#         registry: ToolRegistry,
#         gateway: GatewayClient,
#         events: EventBus,
#         approvals: ApprovalGate,
#         repo: RunRepository,
#         max_parallel: int,
#         max_run_seconds: int,
#     ) -> None:
#         """Store injected dependencies (fakes in tests)."""
#         self.registry = registry
#         self.gateway = gateway
#         self.events = events
#         self.approvals = approvals
#         self.repo = repo
#         self.max_run_seconds = max_run_seconds
#         self._semaphore = asyncio.Semaphore(max_parallel)
#         # In-memory state per run (lost on restart - fine for a single-process app).
#         self._tasks: dict[str, asyncio.Task[RunStatus]] = {}
#         self._workflows: dict[str, Workflow] = {}
#         self._outputs: dict[str, dict[str, Any]] = {}
#         self._states: dict[str, dict[str, StepStatus]] = {}
#
#     # start: used by the API and the scheduler. Creates the Run row and launches run()
#     # as a background asyncio Task, returning immediately (HTTP 202 Accepted).
#     async def start(self, workflow: Workflow, trigger: str = "manual") -> str:
#         """Create a run and execute it in the background; return the run id."""
#         run = await asyncio.to_thread(self.repo.create_run, workflow.id, trigger)
#         self._tasks[run.id] = asyncio.create_task(self.run(workflow, run.id))
#         return run.id
#
#     async def run(self, workflow: Workflow, run_id: str) -> RunStatus:
#         """Execute every layer of the DAG and return the final run status."""
#         bind_run_context(run_id)  # BEFORE creating step tasks, so they inherit run_id
#         self._workflows[run_id] = workflow
#         self._outputs.setdefault(run_id, {})
#         self._states[run_id] = {s.id: StepStatus.pending for s in workflow.steps}
#         return await self._execute(run_id, self._run_layers(run_id, workflow))
#
#     # _execute: shared "envelope" for run() and retries: status running -> body ->
#     # final status. `finally` guarantees a run_finished event even on crash/cancel.
#     async def _execute(self, run_id: str, body: Any) -> RunStatus:
#         """Run `body` (a coroutine) with the global timeout and terminal bookkeeping."""
#         status = RunStatus.failed
#         await asyncio.to_thread(self.repo.set_run_status, run_id, RunStatus.running)
#         await self.events.publish(run_id, EventType.run_started, {})
#         try:
#             await asyncio.wait_for(body, self.max_run_seconds)
#             states = self._states[run_id].values()
#             ok = all(s == StepStatus.succeeded for s in states)
#             status = RunStatus.succeeded if ok else RunStatus.failed
#         except asyncio.CancelledError:
#             status = RunStatus.cancelled
#             raise  # never swallow cancellation
#         except asyncio.TimeoutError:
#             log.warning("run_timeout", seconds=self.max_run_seconds)
#         finally:
#             await asyncio.to_thread(self.repo.set_run_status, run_id, status)
#             await self.events.publish(run_id, EventType.run_finished, {"status": status.value})
#         return status
#
#     async def _run_layers(
#         self, run_id: str, workflow: Workflow, only: set[str] | None = None
#     ) -> None:
#         """Run layer after layer; `only` limits the run to some steps (used by retry)."""
#         states = self._states[run_id]
#         for layer in topological_layers(workflow.steps):
#             batch = []
#             for sid in layer:
#                 step = workflow.step(sid)
#                 if step is None or (only is not None and sid not in only):
#                     continue
#                 upstream = ancestors(sid, workflow.steps)
#                 if any(states[a] != StepStatus.succeeded for a in upstream):
#                     await self._skip(run_id, step, "an upstream step did not succeed")
#                 else:
#                     batch.append(self._guarded(run_id, step))
#             await asyncio.gather(*batch)  # the parallel part
#
#     async def _guarded(self, run_id: str, step: Step) -> None:
#         """Limit how many steps run at the same time."""
#         async with self._semaphore:
#             try:
#                 await self._run_step(run_id, step, self._outputs[run_id])
#             except Exception as exc:  # a bug in one step must not abort its siblings
#                 log.exception("step_crashed", step_id=step.id)
#                 await self._fail(
#                     run_id, StepRun(run_id=run_id, step_id=step.id), f"internal error: {exc}"
#                 )
#
#     async def _record(
#         self, run_id: str, step_run: StepRun, status: StepStatus, **extra: Any
#     ) -> None:
#         """Persist the StepRun and publish a step_status event."""
#         step_run.status = status
#         self._states[run_id][step_run.step_id] = status
#         await asyncio.to_thread(self.repo.upsert_step_run, step_run)
#         payload = {"status": status.value, "attempt": step_run.attempt, **extra}
#         await self.events.publish(run_id, EventType.step_status, payload, step_run.step_id)
#
#     async def _skip(self, run_id: str, step: Step, reason: str) -> None:
#         """Mark a step skipped without running it."""
#         await self._record(
#             run_id, StepRun(run_id=run_id, step_id=step.id), StepStatus.skipped, error=reason
#         )
#
#     async def _fail(self, run_id: str, step_run: StepRun, error: str) -> None:
#         """Mark a step failed with a readable error."""
#         step_run.error = error
#         await self._record(run_id, step_run, StepStatus.failed, error=error)
#
#     # _run_step: the safety checklist for ONE step. It never raises for normal failures:
#     # it records them, so one failing step cannot cancel its siblings in gather().
#     async def _run_step(self, run_id: str, step: Step, outputs: dict[str, Any]) -> None:
#         """Validate, gate, call and record one step (never raises for step failures)."""
#         previous = await asyncio.to_thread(self.repo.latest_step_run, run_id, step.id)
#         attempt = (previous.attempt + 1) if previous else 1
#         step_run = StepRun(run_id=run_id, step_id=step.id, attempt=attempt, input=step.arguments)
#         try:
#             tool = self.registry.get(step.server, step.tool)  # 1. allowlist (default deny)
#             args = resolve_arguments(step.arguments, outputs)  # 2. {{steps.x.output}}
#         except (ToolNotAllowedError, TemplateError) as exc:
#             return await self._fail(run_id, step_run, str(exc))
#         step_run.input = args
#         problems = self.registry.validate_arguments(tool, args)  # 3. schema check
#         if problems:
#             return await self._fail(run_id, step_run, "; ".join(problems))
#         if self.registry.effective_requires_approval(step):  # 4. human in the loop
#             await self._record(run_id, step_run, StepStatus.awaiting_approval)
#             details = {
#                 "risk": tool.risk.value,
#                 "tool": tool.name,
#                 "server": tool.server,
#                 "arguments_preview": _preview(args),
#             }
#             decision = await self.approvals.wait(run_id, step.id, details=details)
#             if not decision.approved:
#                 return await self._record(
#                     run_id,
#                     step_run,
#                     StepStatus.skipped,
#                     error=f"not approved ({decision.reason})",
#                 )
#         await self._call_with_retries(run_id, step, tool, args, step_run, outputs)  # 5.
#
#     # _call_with_retries: retry ONLY read tools automatically. Repeating a write could
#     # create two notes / two GitHub issues if the first call actually worked.
#     async def _call_with_retries(
#         self,
#         run_id: str,
#         step: Step,
#         tool: ToolInfo,
#         args: dict[str, Any],
#         step_run: StepRun,
#         outputs: dict[str, Any],
#     ) -> None:
#         """Call the tool, retrying transient errors/timeouts for read-only tools."""
#         policy = step.retry_policy
#         for n in range(1, policy.max_attempts + 1):
#             await self._record(run_id, step_run, StepStatus.running)
#             started = time.perf_counter()
#             kind, error = None, ""
#             try:
#                 result = await self.gateway.call_tool(
#                     step.tool, args, tool.timeout_s or step.timeout_s
#                 )
#                 if result.ok:
#                     step_run.output = result.content
#                     step_run.duration_ms = int((time.perf_counter() - started) * 1000)
#                     outputs[step.id] = result.content
#                     return await self._record(
#                         run_id,
#                         step_run,
#                         StepStatus.succeeded,
#                         duration_ms=step_run.duration_ms,
#                         output_preview=_preview(result.content),
#                     )
#                 error = f"tool error: {_preview(result.content)}"
#             except GatewayTimeoutError as exc:
#                 kind, error = "timeout", str(exc)
#             except GatewayError as exc:
#                 kind, error = "transient", str(exc)
#             can_retry = kind in policy.retry_on and tool.risk == RiskLevel.read
#             if not can_retry or n == policy.max_attempts:
#                 return await self._fail(run_id, step_run, error)
#             await asyncio.sleep(policy.backoff_s * 2 ** (n - 1))
#             step_run.attempt += 1
#
#     # cancel: reject pending approvals (so waits return) and cancel the task.
#     # Calling it twice, or on a finished run, does nothing (idempotent).
#     async def cancel(self, run_id: str) -> None:
#         """Cancel a run; idempotent."""
#         self.approvals.cancel_run(run_id)
#         task = self._tasks.get(run_id)
#         if task is not None and not task.done():
#             task.cancel()
#             await asyncio.gather(task, return_exceptions=True)  # wait for cleanup
#
#     # retry_step (M7): only a FAILED step can be retried. Edited arguments replace the
#     # old ones; the step goes through ALL checks again (allowlist, schema, approval).
#     # When it succeeds, its skipped descendants run too.
#     async def retry_step(
#         self, run_id: str, step_id: str, arguments: dict[str, Any] | None
#     ) -> None:
#         """Re-run one failed step (optionally with edited arguments), then its dependants."""
#         workflow = self._workflows.get(run_id)
#         states = self._states.get(run_id, {})
#         if workflow is None or states.get(step_id) != StepStatus.failed:
#             raise RetryNotAllowedError(f"step {step_id} is not a failed step of run {run_id}")
#         step = workflow.step(step_id)
#         assert step is not None  # [noqa: S101 ](states only contains ids of this workflow)
#         if arguments is not None:
#             step.arguments = arguments
#         todo = descendants(step_id, workflow.steps)
#
#         async def body() -> None:
#             await self._run_step(run_id, step, self._outputs[run_id])
#             await self._run_layers(run_id, workflow, only=todo)
#
#         self._tasks[run_id] = asyncio.create_task(self._execute(run_id, body()))
