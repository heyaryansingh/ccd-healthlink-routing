"""Condition evaluators for rules."""

from __future__ import annotations

from typing import Any


def _resolve_field(context: dict[str, Any], field: str) -> Any:
    value: Any = context
    for part in field.split("."):
        if isinstance(value, dict):
            value = value.get(part)
        else:
            value = getattr(value, part, None)
    return value


def evaluate_condition(context: dict[str, Any], field: str, operator: str, expected: Any) -> bool:
    actual = _resolve_field(context, field)
    if operator == "eq":
        return actual == expected
    if operator == "contains":
        if isinstance(actual, list):
            return str(expected).lower() in [str(item).lower() for item in actual]
        return str(expected).lower() in str(actual or "").lower()
    if operator == "gte":
        return actual is not None and actual >= expected
    if operator == "lte":
        return actual is not None and actual <= expected
    if operator == "in":
        return actual in expected
    return False
