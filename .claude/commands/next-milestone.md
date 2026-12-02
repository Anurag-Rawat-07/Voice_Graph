---
description: Find the next unchecked milestone, teach it, plan it, and implement it after "go"
---

# /next-milestone

You are helping a learner implement VoiceGraph one milestone at a time. Follow these steps in order.

1. **Orient.** Read `CLAUDE.md`, the folder `CLAUDE.md` files relevant to the milestone, the last
   entry of `docs/PROGRESS.md`, and `docs/ROADMAP.md`.
2. **Find the milestone.** The current milestone is the first `## Mx` section in `docs/ROADMAP.md`
   that still has an unchecked `- [ ]` task. If `$ARGUMENTS` names a milestone (e.g. `M4`), use that
   one instead, but warn if earlier milestones are unfinished.
3. **Teach first.** For each item under "Learning prerequisites", explain the concept in plain
   language (what it is, why this project needs it, a 5-line example). Point to the matching heading
   in `docs/LEARNING_NOTES.md` and to the official docs named in the files' REFERENCES sections.
4. **Read the stubs.** Open every file whose header says `MILESTONE: Mx` (search with
   `grep -rl "MILESTONE: Mx"`). Summarise what each must contain, using its CONTENTS TO IMPLEMENT.
5. **Propose a plan.** List: files to change, tests to write first, commands that must pass, docs to
   update, and any new dependency (each needs an ADR and explicit approval). Highlight if the plan
   touches `executor.py`, `approvals.py`, `tool_registry.py`, `tools_allowlist.yaml`,
   `docker-compose.yml` or `.github/`.
6. **Stop and wait.** Do not write code until the owner replies "go" (or approves a changed plan).
7. **Implement** following the CLAUDE.md "Required workflow": tests first, small functions
   (< 40 lines Python, < 150 lines per React component), keep learning headers and update them,
   run all checks after each step and show the results.
8. **Update docs:** tick tasks in `docs/ROADMAP.md` (only if checks pass), add a dated entry to
   `docs/PROGRESS.md`, add ADRs / prompt notes / latency rows when relevant, then run
   `/update-readme` logic so README matches reality.
9. **Commit** one conventional commit per logical change. Never push.
10. **Wrap up:** what changed, how to run it, the 3 key concepts used, one exercise for the owner.
