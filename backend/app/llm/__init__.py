# =====================================================================================
# PURPOSE: everything that talks to LLMs: client factory, planner, debugger, versioned prompts.
# MILESTONE: M3 (client, planner, prompts), M7 (debugger).
# LEARN FIRST: OpenAI-compatible chat completions, JSON output, prompt injection (ROADMAP M3).
# CONTENTS TO IMPLEMENT: nothing here; import from submodules.
# EDGE CASES & SAFETY: no module here may execute model output; it is parsed and validated only.
# TESTS: tests/unit/test_planner.py, tests/evals/.
# REFERENCES: see submodules.
# =====================================================================================
"""LLM clients, planner, debugger and prompts."""
