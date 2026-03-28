"""Validate stage."""

from __future__ import annotations

from models import GroceryListInput, Order, OrderStatus, ValidationResult
from models.order import utc_now
from rules import RulesEngine


def validate_order(order: Order, grocery_list: GroceryListInput, engine: RulesEngine) -> tuple[Order, ValidationResult]:
    validation = engine.evaluate(grocery_list)
    order.validation_result = validation.model_dump(mode="json")
    order.substitutions_suggested = validation.substitutions_suggested
    order.updated_at = utc_now()
    order.status = OrderStatus.EXCEPTION if validation.status == "failed" else OrderStatus.VALIDATED
    return order, validation
