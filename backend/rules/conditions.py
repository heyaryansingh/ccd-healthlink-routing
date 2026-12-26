"""Condition evaluators for rules."""

from __future__ import annotations

import re
from typing import Any


def _resolve_field(context: dict[str, Any], field: str) -> Any:
    value: Any = context
    for part in field.split("."):
        if isinstance(value, dict):
            value = value.get(part)
        else:
            value = getattr(value, part, None)
    return value


def _mentions(entry: str, term: str) -> bool:
    """Whether a free-text profile entry names ``term``, in singular or plural.

    Allergies are typed by people: "Peanut", "peanuts" and "Severe peanut
    allergy" must all trigger a rule written for "peanuts". Whole words only, so
    "nuts" does not match "peanuts", and "dairy-free" is not an entry for "dairy".
    """

    def words(text: str) -> str:
        return " ".join(re.sub(r"[-_]", " ", text.lower()).split())

    stem = words(term).removesuffix("s")
    return bool(stem) and re.search(rf"\b{re.escape(stem)}s?\b(?! free\b)", words(entry)) is not None


def evaluate_condition(context: dict[str, Any], field: str, operator: str, expected: Any) -> bool:
    actual = _resolve_field(context, field)
    if operator == "eq":
        return actual == expected
    if operator == "contains":
        if isinstance(actual, list):
            return any(_mentions(str(item), str(expected)) for item in actual)
        return str(expected).lower() in str(actual or "").lower()
    if operator == "gte":
        return actual is not None and actual >= expected
    if operator == "lte":
        return actual is not None and actual <= expected
    if operator == "in":
        return actual in expected
    return False
