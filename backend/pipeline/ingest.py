"""Ingest stage."""

from __future__ import annotations

from models import GroceryListInput, Order, OrderStatus
from models.order import utc_now


def create_order_from_grocery_list(order_id: str, grocery_list: GroceryListInput) -> Order:
    now = utc_now()
    return Order(
        order_id=order_id,
        grocery_list_id=grocery_list.grocery_list_id,
        customer=grocery_list.customer,
        meal_plan_id=grocery_list.meal_plan_id,
        status=OrderStatus.PENDING,
        items=grocery_list.items,
        delivery_window=grocery_list.delivery_window,
        created_at=now,
        updated_at=now,
    )
