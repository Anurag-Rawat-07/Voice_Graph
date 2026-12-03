# =====================================================================================
# backend/app/workflow/templating.py
# PURPOSE: resolve references like {{steps.fetch_page.output}} or
#   {{steps.find_notes.output.0.id}} inside step arguments, using outputs of already-finished
#   steps — safely, as pure data substitution.
# MILESTONE: M5.
# LEARN FIRST: regular expressions, recursive traversal of JSON-like data, why eval/str.format/
#   Jinja on untrusted strings is dangerous (template injection) (ROADMAP M5).
#
# CONTENTS TO IMPLEMENT:
#   REFERENCE_PATTERN: compiled regex for {{ steps.<id>.output(.<path>)* }}
#       id: [a-z][a-z0-9_]*; path segments: [A-Za-z0-9_-]+ (digits index lists)
#   class TemplateError(Exception): step_id, reference, reason
#   def find_references(arguments: dict[str, Any]) -> set[str]
#       walk dicts/lists/strings; return referenced step ids (used by graph.validate_graph).
#   def resolve_arguments(arguments: dict[str, Any], outputs: dict[str, Any]) -> dict[str, Any]
#       deep-copy; for each string value:
#         - if the WHOLE string is one reference -> replace with the referenced value as-is
#           (keeps type: list/dict/number)
#         - if the reference is embedded in text -> substitute str(value) / json.dumps for
#           dict/list
#       missing step output or bad path -> TemplateError (step fails with a clear message).
#   def lookup_path(value: Any, path: list[str]) -> Any
#
# EDGE CASES & SAFETY: substitution is ONE PASS: text inserted from a tool output is never
#   re-scanned for {{...}} (prevents injection via outputs); no expressions, filters or code;
#   limit the substituted size (e.g. 64 KB per value, truncate + note); keys are not templated.
# TESTS: tests/unit/test_templating.py — whole-value keeps type; embedded becomes string; nested
#   path into list index; missing output -> TemplateError; output containing "{{steps.x.output}}"
#   is inserted literally and not resolved again; non-string values untouched.
# REFERENCES: Python docs "re — Regular expression operations"; OWASP "Server-Side Template
#   Injection".
# =====================================================================================
"""Safe resolution of {{steps.<id>.output}} references."""

from __future__ import annotations

from typing import Any


class TemplateError(Exception):
    """A reference could not be resolved. TODO(M5): step_id, reference, reason."""


def find_references(arguments: dict[str, Any]) -> set[str]:
    """Return the ids of steps referenced anywhere in the arguments."""
    raise NotImplementedError("Milestone M5")


def resolve_arguments(arguments: dict[str, Any], outputs: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of arguments with references replaced by step outputs (one pass)."""
    raise NotImplementedError("Milestone M5")


def lookup_path(value: Any, path: list[str]) -> Any:
    """Follow dict keys / list indices into a value."""
    raise NotImplementedError("Milestone M5")


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Safe resolution of {{steps.<id>.output}} references."""
#
# from __future__ import annotations
#
# import copy
# import json
# import re
# from typing import Any
#
# # Matches {{steps.<id>.output}} or {{ steps.<id>.output.0.title }} (spaces allowed).
# #   group "id"   -> the step id
# #   group "path" -> ".0.title" (optional) — dict keys or list indexes after "output"
# REFERENCE_PATTERN = re.compile(
#     r"\{\{\s*steps\.(?P<id>[a-z][a-z0-9_]*)\.output(?P<path>(?:\.[A-Za-z0-9_-]+)*)\s*\}\}"
# )
# MAX_INSERTED_CHARS = 64_000
#
#
# class TemplateError(Exception):
#     """A reference could not be resolved."""
#
#     def __init__(self, step_id: str, reference: str, reason: str) -> None:
#         """Keep the details so the executor can show a clear error for the step."""
#         super().__init__(f"cannot resolve {reference!r}: {reason}")
#         self.step_id = step_id
#         self.reference = reference
#         self.reason = reason
#
#
# def _walk_strings(value: Any) -> list[str]:
#     """Collect every string inside nested dicts/lists (keys are NOT templated)."""
#     if isinstance(value, str):
#         return [value]
#     if isinstance(value, dict):
#         return [s for v in value.values() for s in _walk_strings(v)]
#     if isinstance(value, list):
#         return [s for v in value for s in _walk_strings(v)]
#     return []
#
#
# # find_references: used by graph.validate_graph to check that a step only reads outputs
# # of steps it (transitively) depends on.
# def find_references(arguments: dict[str, Any]) -> set[str]:
#     """Return the ids of steps referenced anywhere in the arguments."""
#     return {
#         m.group("id") for s in _walk_strings(arguments) for m in REFERENCE_PATTERN.finditer(s)
#     }
#
#
# # lookup_path: follow "0" / "title" segments into the output.
# # Digits index into lists, anything else is a dict key. No attribute access, no code.
# def lookup_path(value: Any, path: list[str]) -> Any:
#     """Follow dict keys / list indices into a value."""
#     current = value
#     for segment in path:
#         if isinstance(current, list) and segment.isdigit() and int(segment) < len(current):
#             current = current[int(segment)]
#         elif isinstance(current, dict) and segment in current:
#             current = current[segment]
#         else:
#             raise KeyError(segment)
#     return current
#
#
# def _resolve_match(match: re.Match[str], outputs: dict[str, Any]) -> Any:
#     """Return the value one reference points at, or raise TemplateError."""
#     step_id = match.group("id")
#     if step_id not in outputs:
#         raise TemplateError(step_id, match.group(0), f"step '{step_id}' has no output")
#     path = [p for p in match.group("path").split(".") if p]
#     try:
#         return lookup_path(outputs[step_id], path)
#     except KeyError as exc:
#         raise TemplateError(step_id, match.group(0), f"path segment {exc} not found") from exc
#
#
# def _as_text(value: Any) -> str:
#     """Text form used when a reference is embedded inside a longer string."""
#     text = value if isinstance(value, str) else json.dumps(value, default=str)
#     return text[:MAX_INSERTED_CHARS]
#
#
# # _resolve_string: the heart of safety. re.sub scans the ORIGINAL string once; text we
# # insert is never scanned again, so a tool output containing "{{steps.x.output}}" stays
# # literal (no injection through outputs).
# def _resolve_string(text: str, outputs: dict[str, Any]) -> Any:
#     """Resolve references in one string value."""
#     whole = REFERENCE_PATTERN.fullmatch(text.strip())
#     if whole:  # the string IS one reference -> keep the original type (list, dict, int...)
#         return _resolve_match(whole, outputs)
#     return REFERENCE_PATTERN.sub(lambda m: _as_text(_resolve_match(m, outputs)), text)
#
#
# def _resolve_value(value: Any, outputs: dict[str, Any]) -> Any:
#     """Recursively resolve strings inside dicts/lists; other values are untouched."""
#     if isinstance(value, str):
#         return _resolve_string(value, outputs)
#     if isinstance(value, dict):
#         return {k: _resolve_value(v, outputs) for k, v in value.items()}
#     if isinstance(value, list):
#         return [_resolve_value(v, outputs) for v in value]
#     return value
#
#
# def resolve_arguments(arguments: dict[str, Any], outputs: dict[str, Any]) -> dict[str, Any]:
#     """Return a copy of arguments with references replaced by step outputs (one pass)."""
#     resolved: dict[str, Any] = _resolve_value(copy.deepcopy(arguments), outputs)
#     return resolved
