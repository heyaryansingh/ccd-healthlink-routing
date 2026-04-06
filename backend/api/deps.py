"""Shared API dependencies and service helpers.

This module provides core dependency injection and business logic helpers
for the CCD-HealthLink routing API. It centralizes order processing,
rule management, and export generation.

Functions:
    repository: Get the active data repository instance.
    list_rules: Retrieve all active routing rules, seeding defaults if empty.
    refresh_exports: Regenerate vendor feeds, picklists, and manifests.
    process_new_order: Create and validate a new order from grocery list input.
    get_order_or_404: Retrieve an order by ID or raise HTTP 404.
    transition_order: Update order status with validation and event logging.

Example:
    >>> from api.deps import process_new_order, get_order_or_404
    >>> order = process_new_order(grocery_list_input)
    >>> retrieved = get_order_or_404(order.order_id)
"""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from fastapi import HTTPException

from models import GroceryListInput, Order, OrderStatus, Rule, StatusEvent
from pipeline import create_order_from_grocery_list, generate_exports_for_orders, validate_order
from pipeline.export import exports_to_csv
from rules import RulesEngine, default_rules
from services import get_repository


def repository():
    """Get the active data repository instance.

    Returns:
        Repository: The configured repository for data persistence.
    """
    return get_repository()


def list_rules() -> list[Rule]:
    """Retrieve all active routing rules, seeding defaults if empty.

    Returns:
        list[Rule]: List of validated Rule instances. Seeds default rules
            on first call if repository is empty.
    """
    repo = repository()
    rules = [Rule.model_validate(rule) for rule in repo.list_rules()]
    if rules:
        return rules
    seeded = default_rules()
    for rule in seeded:
        repo.save_rule(rule.model_dump(mode="json"))
    return seeded


def refresh_exports() -> dict:
    """Regenerate vendor feeds, picklists, and manifests for active orders.

    Processes all orders with status VALIDATED through DELIVERED and
    generates fresh export documents.

    Returns:
        dict: Contains 'vendor_feeds', 'picklist', 'manifest', and 'csv' keys
            with the generated export data.
    """
    repo = repository()
    active_orders = [
        Order.model_validate(order)
        for order in repo.list_orders()
        if order["status"] in {OrderStatus.VALIDATED, OrderStatus.SOURCING, OrderStatus.PACKED, OrderStatus.OUT_FOR_DELIVERY, OrderStatus.DELIVERED}
    ]
    vendor_feeds, picklist, manifest = generate_exports_for_orders(active_orders)
    repo.exports = {"vendor_feeds": {}, "picklists": {}, "manifests": {}}
    for feed in vendor_feeds:
        repo.save_export("vendor_feeds", feed.feed_id, feed.model_dump(mode="json"))
    repo.save_export("picklists", picklist.picklist_id, picklist.model_dump(mode="json"))
    repo.save_export("manifests", manifest.manifest_id, manifest.model_dump(mode="json"))
    return {
        "vendor_feeds": vendor_feeds,
        "picklist": picklist,
        "manifest": manifest,
        "csv": exports_to_csv(vendor_feeds, picklist, manifest),
    }


def process_new_order(grocery_list: GroceryListInput) -> Order:
    """Create and validate a new order from grocery list input.

    Generates a unique order ID, runs validation through the rules engine,
    logs a status event, and refreshes exports.

    Args:
        grocery_list: Input containing items, customer info, and delivery preferences.

    Returns:
        Order: The newly created and validated order.
    """
    repo = repository()
    order = create_order_from_grocery_list(f"ord_{uuid4().hex[:8]}", grocery_list)
    repo.save_order(order.model_dump(mode="json"))
    engine = RulesEngine(list_rules())
    order, _validation = validate_order(order, grocery_list, engine)
    repo.save_order(order.model_dump(mode="json"))
    event = StatusEvent(
        event_id=f"evt_{uuid4().hex[:8]}",
        order_id=order.order_id,
        previous_status=OrderStatus.PENDING,
        status=order.status,
        updated_by="system",
        notes="Automated validation completed.",
    )
    repo.save_status_event(event.model_dump(mode="json"))
    refresh_exports()
    return order


def get_order_or_404(order_id: str) -> Order:
    """Retrieve an order by ID or raise HTTP 404.

    Args:
        order_id: Unique order identifier.

    Returns:
        Order: The validated order instance.

    Raises:
        HTTPException: 404 if order not found.
    """
    repo = repository()
    order = repo.get_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found")
    return Order.model_validate(order)


def transition_order(order: Order, new_status: OrderStatus, updated_by: str, notes: str | None) -> Order:
    """Update order status with validation and event logging.

    Validates the status transition against allowed state machine rules,
    updates the order, logs a status event, and refreshes exports.

    Args:
        order: The order to update.
        new_status: Target status to transition to.
        updated_by: Identifier of user/system making the change.
        notes: Optional notes about the transition.

    Returns:
        Order: The updated order with new status.

    Raises:
        HTTPException: 400 if transition is not allowed by state machine.
    """
    repo = repository()
    allowed = {
        OrderStatus.PENDING: {OrderStatus.VALIDATED, OrderStatus.EXCEPTION},
        OrderStatus.VALIDATED: {OrderStatus.SOURCING, OrderStatus.EXCEPTION},
        OrderStatus.SOURCING: {OrderStatus.PACKED, OrderStatus.EXCEPTION},
        OrderStatus.PACKED: {OrderStatus.OUT_FOR_DELIVERY, OrderStatus.EXCEPTION},
        OrderStatus.OUT_FOR_DELIVERY: {OrderStatus.DELIVERED, OrderStatus.EXCEPTION},
        OrderStatus.DELIVERED: set(),
        OrderStatus.EXCEPTION: {OrderStatus.PENDING, OrderStatus.VALIDATED},
    }
    if new_status not in allowed[order.status]:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status transition from {order.status} to {new_status}",
        )
    previous_status = order.status
    order.status = new_status
    order.updated_at = datetime.now(timezone.utc)
    repo.save_order(order.model_dump(mode="json"))
    event = StatusEvent(
        event_id=f"evt_{uuid4().hex[:8]}",
        order_id=order.order_id,
        previous_status=previous_status,
        status=new_status,
        updated_by=updated_by,
        notes=notes,
    )
    repo.save_status_event(event.model_dump(mode="json"))
    refresh_exports()
    return order
