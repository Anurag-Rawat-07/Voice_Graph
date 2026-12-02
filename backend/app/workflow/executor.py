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
