"""Rules engine implementation.

This module provides the core business rules evaluation engine for validating
grocery orders against configurable rules including item restrictions,
quantity limits, dietary warnings, and delivery cutoff times.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from models import GroceryListInput, Rule, ValidationIssue, ValidationResult
from models.order import Item
from models.rules import RuleSeverity, RuleType

from .actions import append_substitution, build_issue
from .conditions import evaluate_condition


class RulesEngine:
    """Business rules evaluation engine for grocery order validation.

    Evaluates a configurable set of rules against grocery orders to identify
    validation issues, blocked items, and suggested substitutions.

    Attributes:
        rules: List of active Rule objects sorted by priority (highest first).

    Example:
        >>> engine = RulesEngine(active_rules)
        >>> result = engine.evaluate(grocery_list)
        >>> if result.status == "failed":
        ...     handle_validation_failure(result.issues)
    """

    def __init__(self, rules: list[Rule]) -> None:
        """Initialize the rules engine with a list of rules.

        Args:
            rules: List of Rule objects. Only active rules are retained,
                   sorted by priority in descending order.
        """
        self.rules = sorted((rule for rule in rules if rule.active), key=lambda rule: rule.priority, reverse=True)

    def evaluate(self, grocery_list: GroceryListInput) -> ValidationResult:
        issues: list[ValidationIssue] = []
        substitutions: list[dict] = []
        issues.extend(self._schema_checks(grocery_list))

        for rule in self.rules:
            if rule.rule_type == RuleType.CUTOFF_TIME:
                self._apply_cutoff_rule(rule, grocery_list, issues)
                continue

            for item in grocery_list.items:
                context = {
                    "customer": grocery_list.customer.model_dump(),
                    "category": item.category,
                    "item": item.model_dump(),
                    "name": item.name,
                    "quantity": item.quantity,
                }
                if rule.conditions and not all(
                    evaluate_condition(context, condition.field, condition.operator, condition.value)
                    for condition in rule.conditions
                ):
                    continue
                self._apply_item_rule(rule, grocery_list, item, issues, substitutions)

        status = "passed"
        severities = {issue.severity for issue in issues}
        if RuleSeverity.ERROR in severities:
            status = "failed"
        elif issues:
            status = "warnings"
        return ValidationResult(status=status, issues=issues, substitutions_suggested=substitutions)

    def _schema_checks(self, grocery_list: GroceryListInput) -> list[ValidationIssue]:
        recognized_units = {"lb", "oz", "each", "bunch", "pack", "bag", "ct"}
        issues: list[ValidationIssue] = []
        for item in grocery_list.items:
            if item.unit not in recognized_units:
                issues.append(
                    ValidationIssue(
                        code="unknown_unit",
                        message=f"Item {item.name} uses unsupported unit '{item.unit}'.",
                        severity=RuleSeverity.ERROR,
                        item_id=item.item_id,
                    )
                )
        return issues

    def _apply_item_rule(
        self,
        rule: Rule,
        grocery_list: GroceryListInput,
        item: Item,
        issues: list[ValidationIssue],
        substitutions: list[dict],
    ) -> None:
        lowered_name = item.name.lower()
        for action in rule.actions:
            if action.action_type == "block_contains" and str(action.target).lower() in lowered_name:
                issue = build_issue(action, rule.rule_id, "blocked_item")
                issue.item_id = item.item_id
                issues.append(issue)
                if item.substitution_ok:
                    append_substitution(substitutions, item.item_id, item.name, f"substitute for {item.name}")
            elif action.action_type == "warn_contains" and str(action.target).lower() in lowered_name:
                issue = build_issue(action, rule.rule_id, "dietary_warning")
                issue.item_id = item.item_id
                issues.append(issue)
            elif action.action_type == "max_quantity" and item.quantity > float(action.value):
                issue = build_issue(action, rule.rule_id, "quantity_limit_exceeded")
                issue.item_id = item.item_id
                issues.append(issue)

    def _apply_cutoff_rule(
        self,
        rule: Rule,
        grocery_list: GroceryListInput,
        issues: list[ValidationIssue],
    ) -> None:
        requested_date = grocery_list.delivery_window.date
        created_at = grocery_list.created_at.astimezone(timezone.utc)
        next_day = (created_at.date() + timedelta(days=1)) == requested_date
        for action in rule.actions:
            if action.action_type != "cutoff_next_day":
                continue
            hour = int((action.value or {}).get("hour", 18))
            if next_day and created_at.hour >= hour:
                issues.append(build_issue(action, rule.rule_id, "cutoff_warning"))
