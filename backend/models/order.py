"""Order and grocery list models."""

from __future__ import annotations

from datetime import date, datetime, time, timezone
from enum import StrEnum

from pydantic import BaseModel, Field, model_validator

from .customer import Customer


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class OrderStatus(StrEnum):
    PENDING = "pending"
    VALIDATED = "validated"
    SOURCING = "sourcing"
    PACKED = "packed"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    EXCEPTION = "exception"


class Item(BaseModel):
    item_id: str
    name: str
    category: str
    quantity: float = Field(gt=0)
    unit: str
    notes: str | None = None
    substitution_ok: bool = True


class DeliveryWindow(BaseModel):
    date: date
    time_start: time
    time_end: time

    @model_validator(mode="after")
    def validate_times(self) -> "DeliveryWindow":
        if self.time_end <= self.time_start:
            raise ValueError("delivery window end time must be after start time")
        return self

    def display(self) -> str:
        return f"{self.time_start.strftime('%H:%M')}-{self.time_end.strftime('%H:%M')}"


class GroceryListInput(BaseModel):
    grocery_list_id: str
    customer: Customer
    meal_plan_id: str | None = None
    items: list[Item] = Field(min_length=1)
    delivery_window: DeliveryWindow
    created_at: datetime = Field(default_factory=utc_now)


class Order(BaseModel):
    order_id: str
    grocery_list_id: str
    customer: Customer
    meal_plan_id: str | None = None
    status: OrderStatus = OrderStatus.PENDING
    items: list[Item]
    delivery_window: DeliveryWindow
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    validation_result: dict | None = None
    substitutions_suggested: list[dict] = Field(default_factory=list)
    exports: dict = Field(default_factory=dict)

    @property
    def customer_id(self) -> str:
        return self.customer.customer_id
