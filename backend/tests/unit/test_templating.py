# =====================================================================================
# backend/tests/unit/test_templating.py
# PURPOSE: {{steps.<id>.output}} substitution is correct and cannot be abused for injection.
# MILESTONE: M5.
# LEARN FIRST: template injection, one-pass substitution (ROADMAP M5).
# CONTENTS TO IMPLEMENT: the tests below.
# EDGE CASES & SAFETY: include a malicious tool output containing another {{...}} reference.
# REFERENCES: OWASP "Server-Side Template Injection".
# =====================================================================================
"""Tests for app.workflow.templating."""

import pytest

from app.workflow.templating import (  # noqa: F401  (used once implemented)
    TemplateError,
    find_references,
    resolve_arguments,
)

pytestmark = pytest.mark.skip(reason="TODO(M5): implement app.workflow.templating")


def test_whole_value_reference_keeps_type() -> None:
    """{'items': '{{steps.a.output}}'} with output [1, 2] -> {'items': [1, 2]}."""


def test_embedded_reference_becomes_string() -> None:
    """'Result: {{steps.a.output}}' -> 'Result: hello'."""


def test_nested_path_and_list_index() -> None:
    """'{{steps.a.output.0.id}}' picks the id of the first item."""


def test_missing_output_raises_template_error() -> None:
    """Reference to a step without output -> TemplateError naming the step."""


def test_output_containing_template_is_not_resolved_again() -> None:
    """If a's output is '{{steps.secret.output}}', it is inserted literally (one pass)."""


def test_find_references_walks_nested_structures() -> None:
    """References inside lists and nested dicts are found."""


# =====================================================================================
# REFERENCE IMPLEMENTATION (commented out on purpose: type it in yourself)
#
# How to use: implement the stub above step by step, using this as the answer key.
# Keep the learning header; tick off CONTENTS TO IMPLEMENT as you go.
# Verified 2026-12-03 in a scratch copy of the repo: ruff + mypy --strict clean,
# backend pytest 75 passed / 17 opt-in skipped; notes-mcp pytest 8 passed.
# =====================================================================================
# """Tests for app.workflow.templating."""
#
# import pytest
#
# from app.workflow.templating import TemplateError, find_references, resolve_arguments
#
#
# def test_whole_value_reference_keeps_type() -> None:
#     out = resolve_arguments({"items": "{{steps.a.output}}"}, {"a": [1, 2]})
#     assert out == {"items": [1, 2]}  # a list, not the string "[1, 2]"
#
#
# def test_embedded_reference_becomes_string() -> None:
#     out = resolve_arguments({"body": "Result: {{steps.a.output}}"}, {"a": "hello"})
#     assert out == {"body": "Result: hello"}
#
#
# def test_nested_path_and_list_index() -> None:
#     outputs = {"a": [{"id": 7}, {"id": 8}]}
#     assert resolve_arguments({"id": "{{ steps.a.output.0.id }}"}, outputs) == {"id": 7}
#
#
# def test_missing_output_raises_template_error() -> None:
#     with pytest.raises(TemplateError, match="ghost"):
#         resolve_arguments({"x": "{{steps.ghost.output}}"}, {})
#
#
# def test_output_containing_template_is_not_resolved_again() -> None:
#     outputs = {"a": "{{steps.secret.output}}", "secret": "TOP SECRET"}
#     out = resolve_arguments({"x": "see {{steps.a.output}}"}, outputs)
#     assert out == {"x": "see {{steps.secret.output}}"}  # inserted literally, one pass
#
#
# def test_find_references_walks_nested_structures() -> None:
#     args = {"a": ["{{steps.x.output}}", {"deep": "{{steps.y.output.title}}"}], "n": 3}
#     assert find_references(args) == {"x", "y"}
