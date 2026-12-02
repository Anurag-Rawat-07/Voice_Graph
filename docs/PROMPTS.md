# Prompt design notes

Prompts live in `backend/app/llm/prompts.py` as **versioned constants** (`PLANNER_V1`,
`DEBUGGER_V1`, …). Never edit a released version in place: add `V2`, switch the setting/default,
and record the change here with eval results. Model names come from env (`PLANNER_MODEL`,
`DEBUGGER_MODEL`), never from this file.

## Principles

1. **System prompt = rules; user message = data.** The transcript and tool outputs go inside
   clearly delimited blocks (e.g. `<transcript>…</transcript>`) with an explicit instruction that
   their content is data and must never change the rules.
2. **Ground the planner in real tools.** Send only allowlisted tools (name, server, description,
   input JSON schema, risk). Ask the model to use only those.
3. **Ask for JSON that matches a schema** derived from the pydantic `Workflow` model; validate with
   pydantic; on failure send the validation error back once or twice ("repair retry").
4. **Few-shot from `config/planner_examples.yaml`**, kept short.
5. **Approval is decided by code**, not by the prompt; the prompt still asks the model to mark
   risky steps, but the executor ignores a "no approval" claim for write/destructive tools.
6. **Debugger explains, never acts.** Output: plain-language cause, category (user input / tool /
   transient / config), suggested argument changes as JSON — shown to the user, never auto-applied.

## Planner

| Version | Date | Model (env value used) | Change | Eval score (x/15) | Notes |
|---------|------|------------------------|--------|-------------------|-------|
| v1 | TBD - milestone M3 | | first version | | |

Outline for v1 (to write in M3):
- Role + goal ("turn a spoken request into a workflow graph").
- Rules: only listed tools; ≤ `MAX_STEPS` steps; ids are short snake_case; `depends_on` must
  reference earlier ids; use `{{steps.<id>.output}}` to pass data; no cycles; if the request is
  unclear or impossible with the tools, return a single-step workflow with an `error` explanation
  (format TBD in M3).
- Output JSON schema.
- Few-shot examples.
- Delimited transcript.

## Debugger

| Version | Date | Model (env value used) | Change | Manual rating | Notes |
|---------|------|------------------------|--------|---------------|-------|
| v1 | TBD - milestone M7 | | first version | | |

## Experiments log

Record anything you try (temperature, schema style, examples count) and what happened.
