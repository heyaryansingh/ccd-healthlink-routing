"""Validate stage for order processing pipeline.

This module runs business rule validation on incoming grocery orders
using the rules engine to check for dietary restrictions, quantity limits,
cutoff times, and other configurable constraints.
"""

from __future__ import annotations

from models import GroceryListInput, Order, OrderStatus, ValidationResult
from models.order import utc_now
from rules import RulesEngine


def validate_order(order: Order, grocery_list: GroceryListInput, engine: RulesEngine) -> tuple[Order, ValidationResult]:
    """Validate an order against configured business rules.

    Runs the grocery list through the rules engine to check for issues
    such as blocked items, dietary warnings, quantity limits, and
    delivery cutoff times. Updates the order status based on results.

    Args:
        order: The Order record to update with validation results.
        grocery_list: The input grocery list with items and customer info.
        engine: Configured RulesEngine instance with active rules.

    Returns:
        A tuple containing:
            - Order: The updated order with validation_result and status
            - ValidationResult: Detailed validation issues and suggested substitutions
    """
    validation = engine.evaluate(grocery_list)
    order.validation_result = validation.model_dump(mode="json")
    order.substitutions_suggested = validation.substitutions_suggested
    order.updated_at = utc_now()
    order.status = OrderStatus.EXCEPTION if validation.status == "failed" else OrderStatus.VALIDATED
    return order, validation
