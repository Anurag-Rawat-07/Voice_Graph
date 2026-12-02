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
