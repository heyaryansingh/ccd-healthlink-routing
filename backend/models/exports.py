"""Export models for vendor feeds, pick lists, and delivery manifests."""

from __future__ import annotations

from datetime import date, datetime, timezone

from pydantic import BaseModel, Field, computed_field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class VendorFeedItem(BaseModel):
    order_id: str
    sku: str
    name: str
    quantity: float
    unit: str
    unit_price: float

    @computed_field
    @property
    def total_price(self) -> float:
        return round(self.quantity * self.unit_price, 2)


class VendorFeed(BaseModel):
    feed_id: str
    vendor_id: str
    vendor_name: str
    requested_delivery: date
    generated_at: datetime = Field(default_factory=utc_now)
    items: list[VendorFeedItem] = Field(default_factory=list)

    @computed_field
    @property
    def total_items(self) -> int:
        return len(self.items)

    @computed_field
    @property
    def total_value(self) -> float:
        return round(sum(item.total_price for item in self.items), 2)


class PickListItem(BaseModel):
    bin_location: str
    sku: str
    name: str
    quantity: float
    unit: str
    picked: bool = False
    packed: bool = False


class PickListOrder(BaseModel):
    order_id: str
    customer_name: str
    priority: int
    items: list[PickListItem] = Field(default_factory=list)
    special_instructions: str | None = None
    allergy_alerts: list[str] = Field(default_factory=list)


class PickList(BaseModel):
    picklist_id: str
    warehouse: str = "CCD Fulfillment Center"
    generated_at: datetime = Field(default_factory=utc_now)
    orders: list[PickListOrder] = Field(default_factory=list)

    @computed_field
    @property
    def total_orders(self) -> int:
        return len(self.orders)


class ManifestStop(BaseModel):
    stop: int
    order_id: str
    customer_name: str
    address: str
    delivery_window: str
    package_count: int
    special_instructions: str | None = None
    contact_phone: str | None = None


class Manifest(BaseModel):
    manifest_id: str
    driver: str = "Unassigned"
    vehicle: str = "Refrigerated Van #3"
    generated_at: datetime = Field(default_factory=utc_now)
    stops: list[ManifestStop] = Field(default_factory=list)

    @computed_field
    @property
    def total_stops(self) -> int:
        return len(self.stops)
