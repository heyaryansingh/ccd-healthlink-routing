"""Default rule definitions."""

from __future__ import annotations

from models.rules import Rule, RuleAction, RuleCondition, RuleSeverity, RuleType


def default_rules() -> list[Rule]:
    return [
        Rule(
            rule_id="rule_peanut_allergy",
            name="Peanut Allergy Protection",
            description="Block peanut-containing items for customers with peanut allergies.",
            rule_type=RuleType.ALLERGY_EXCLUSION,
            priority=100,
            conditions=[RuleCondition(field="customer.allergies", operator="contains", value="peanuts")],
            actions=[
                RuleAction(
                    action_type="block_contains",
                    target="peanut",
                    severity=RuleSeverity.ERROR,
                    message="Item conflicts with peanut allergy profile.",
                )
            ],
        ),
        Rule(
            rule_id="rule_next_day_cutoff",
            name="Next-Day Delivery Cutoff",
            description="Warn when next-day requests are placed after 6 PM UTC.",
            rule_type=RuleType.CUTOFF_TIME,
            priority=90,
            conditions=[],
            actions=[
                RuleAction(
                    action_type="cutoff_next_day",
                    value={"hour": 18},
                    severity=RuleSeverity.WARNING,
                    message="Next-day delivery request is past the preferred cutoff window.",
                )
            ],
        ),
        Rule(
            rule_id="rule_protein_limit",
            name="Protein Quantity Limit",
            description="Limit protein items to 10 lb each.",
            rule_type=RuleType.QUANTITY_LIMIT,
            priority=50,
            conditions=[RuleCondition(field="category", operator="eq", value="protein")],
            actions=[
                RuleAction(
                    action_type="max_quantity",
                    value=10,
                    severity=RuleSeverity.ERROR,
                    message="Protein item exceeds the 10 lb per-item limit.",
                )
            ],
        ),
        Rule(
            rule_id="rule_low_sodium_warning",
            name="Low-Sodium Diet Flag",
            description="Warn on clearly high-sodium items for low-sodium customers.",
            rule_type=RuleType.DIETARY_FLAG,
            priority=40,
            conditions=[
                RuleCondition(
                    field="customer.dietary_preferences",
                    operator="contains",
                    value="low-sodium",
                )
            ],
            actions=[
                RuleAction(
                    action_type="warn_contains",
                    target="canned soup",
                    severity=RuleSeverity.WARNING,
                    message="Item may not align with low-sodium preference.",
                )
            ],
        ),
    ]
