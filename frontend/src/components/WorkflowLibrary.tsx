/*
 * =====================================================================================
 * frontend/src/components/WorkflowLibrary.tsx
 * PURPOSE: list saved workflows, load one into the graph, run it again, and set/clear a cron
 *   schedule.
 * MILESTONE: M8.
 * LEARN FIRST: list + detail UI, cron expressions, human-readable schedules (ROADMAP M8).
 *
 * CONTENTS TO IMPLEMENT:
 *   props: { onLoad(workflowId: string): void }
 *   - data via a small hook calling api.listWorkflows(saved=true) (no fetch here)
 *   - rows: title, created date, schedule (cron + plain-English hint), buttons Load / Run /
 *     Schedule
 *   - schedule editor: cron text input with presets ("every weekday 09:00"), validation error
 *     from the API shown inline; "Remove schedule"
 *   - empty state: "Save a workflow from the graph toolbar to see it here"
 *
 * EDGE CASES & SAFETY: note that scheduled runs still wait for approval on risky steps;
 *   minimum interval enforced by the backend.
 * TESTS: tests/unit/WorkflowLibrary.test.tsx — renders list from mocked api; invalid cron error
 *   shown; Load calls onLoad.
 * REFERENCES: crontab(5) man page (cron syntax); APScheduler docs "CronTrigger".
 * =====================================================================================
 */
import type { ReactElement } from "react";

export interface WorkflowLibraryProps {
  onLoad: (workflowId: string) => void;
}

export function WorkflowLibrary(_props: WorkflowLibraryProps): ReactElement {
  // TODO(M8): saved + scheduled workflows
  return <section aria-label="Workflow library">Library (TODO M8)</section>;
}
