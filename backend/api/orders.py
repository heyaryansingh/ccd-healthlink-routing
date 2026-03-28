"""Order API endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Body, Query
from pydantic import BaseModel, Field

from models import GroceryListInput, OrderStatus
from services import get_repository

from .deps import get_order_or_404, process_new_order, transition_order

router = APIRouter()


class BatchOrdersRequest(BaseModel):
    orders: list[GroceryListInput] = Field(min_length=1)


class StatusUpdateRequest(BaseModel):
    status: OrderStatus
    updated_by: str
    notes: str | None = None


@router.post("")
def create_order(payload: GroceryListInput):
    order = process_new_order(payload)
    return {"order_id": order.order_id, "status": order.status, "order": order}


@router.post("/batch")
def create_orders_batch(payload: BatchOrdersRequest):
    created = [process_new_order(order) for order in payload.orders]
    return {"count": len(created), "orders": created}


@router.get("")
def list_orders(status: Annotated[OrderStatus | None, Query()] = None):
    repo = get_repository()
    orders = repo.list_orders()
    if status:
        orders = [order for order in orders if order["status"] == status]
    return {"orders": orders, "count": len(orders)}


@router.get("/{order_id}")
def get_order(order_id: str):
    repo = get_repository()
    order = get_order_or_404(order_id)
    return {
        **order.model_dump(mode="json"),
        "status_history": repo.list_status_events(order_id),
    }


@router.put("/{order_id}/status")
def update_order_status(order_id: str, payload: StatusUpdateRequest):
    order = get_order_or_404(order_id)
    updated = transition_order(order, payload.status, payload.updated_by, payload.notes)
    return {"order": updated, "status_history": get_repository().list_status_events(order_id)}


@router.post("/{order_id}/reprocess")
def reprocess_order(order_id: str):
    order = get_order_or_404(order_id)
    grocery_list = GroceryListInput(
        grocery_list_id=order.grocery_list_id,
        customer=order.customer,
        meal_plan_id=order.meal_plan_id,
        items=order.items,
        delivery_window=order.delivery_window,
        created_at=order.created_at,
    )
    refreshed = process_new_order(grocery_list)
    return {"reprocessed_from": order_id, "new_order": refreshed}
