"""Shared API dependencies and service helpers."""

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
    return get_repository()


def list_rules() -> list[Rule]:
    repo = repository()
    rules = [Rule.model_validate(rule) for rule in repo.list_rules()]
    if rules:
        return rules
    seeded = default_rules()
    for rule in seeded:
        repo.save_rule(rule.model_dump(mode="json"))
    return seeded


def refresh_exports() -> dict:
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
    repo = repository()
    order = repo.get_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found")
    return Order.model_validate(order)


def transition_order(order: Order, new_status: OrderStatus, updated_by: str, notes: str | None) -> Order:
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
