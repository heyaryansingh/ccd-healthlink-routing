"""Rule action execution helpers."""

from __future__ import annotations

from typing import Any

from models.status import ValidationIssue
from models.rules import RuleAction


def build_issue(action: RuleAction, rule_id: str | None, default_code: str) -> ValidationIssue:
    return ValidationIssue(
        rule_id=rule_id,
        code=default_code,
        message=action.message or default_code.replace("_", " "),
        severity=action.severity,
    )


def append_substitution(
    substitutions: list[dict[str, Any]],
    item_id: str,
    original_item: str,
    replacement: str,
) -> None:
    substitutions.append(
        {
            "item_id": item_id,
            "original_item": original_item,
            "replacement": replacement,
        }
    )
