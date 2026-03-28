"""Mock data generation endpoints."""

from __future__ import annotations

from datetime import datetime, time, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, Query

from models import Address, Customer, DeliveryWindow, GroceryListInput, Item

from .deps import process_new_order
from services import get_repository

router = APIRouter()

CUSTOMER_NAMES = [
    "Jane Doe",
    "John Smith",
    "Nina Patel",
    "Samuel Reed",
    "Maria Lopez",
]

ITEM_CATALOG = [
    ("Salmon Fillet", "protein", 2.0, "lb", "wild-caught preferred", True),
    ("Broccoli", "produce", 1.0, "bunch", "organic preferred", True),
    ("Greek Yogurt", "dairy", 2.0, "pack", None, True),
    ("Canned Soup", "produce", 3.0, "each", None, True),
]


def _mock_order(index: int) -> GroceryListInput:
    customer_name = CUSTOMER_NAMES[index % len(CUSTOMER_NAMES)]
    now = datetime.now(timezone.utc)
    items = []
    for item_index, item in enumerate(ITEM_CATALOG[: 2 + (index % 2)]):
        name, category, qty, unit, notes, substitution_ok = item
        items.append(
            Item(
                item_id=f"item_{index}_{item_index}",
                name=name,
                category=category,
                quantity=qty + (1 if index % 3 == 0 and category == "protein" else 0),
                unit=unit,
                notes=notes,
                substitution_ok=substitution_ok,
            )
        )
    return GroceryListInput(
        grocery_list_id=f"gl_{uuid4().hex[:8]}",
        customer=Customer(
            customer_id=f"cust_{uuid4().hex[:6]}",
            name=customer_name,
            allergies=["peanuts"] if index % 4 == 0 else [],
            dietary_preferences=["low-sodium"] if index % 5 == 0 else [],
            delivery_address=Address(
                street=f"{100 + index} Main St",
                city="Oakland",
                state="CA",
                zip=f"9461{index % 10}",
            ),
            contact_phone="510-555-0100",
        ),
        meal_plan_id=f"mp_{uuid4().hex[:6]}",
        items=items,
        delivery_window=DeliveryWindow(
            date=(now + timedelta(days=2)).date(),
            time_start=time(14, 0),
            time_end=time(18, 0),
        ),
        created_at=now,
    )


@router.post("/generate")
def generate_mock_orders(count: int = Query(default=5, ge=1, le=50)):
    orders = [process_new_order(_mock_order(index)) for index in range(count)]
    return {"count": len(orders), "orders": orders}


@router.get("/example")
def get_example_order():
    return _mock_order(0)


@router.post("/reset")
def reset_demo_data():
    get_repository().reset()
    return {"status": "reset"}
