"""Vendor feed transformer."""

from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta

from models import Order, VendorFeed, VendorFeedItem

VENDOR_BY_CATEGORY = {
    "produce": ("vendor_201", "Bay Area Produce Co"),
    "protein": ("vendor_101", "Ocean Ranch Proteins"),
    "dairy": ("vendor_301", "Golden State Dairy"),
}

PRICE_BY_CATEGORY = {
    "produce": 3.49,
    "protein": 12.99,
    "dairy": 5.99,
}


def build_vendor_feeds(orders: list[Order]) -> list[VendorFeed]:
    # One feed per vendor and delivery date: a feed carries a single
    # requested_delivery, so orders for different days cannot share one.
    grouped: dict[tuple[str, str, date], list[VendorFeedItem]] = defaultdict(list)
    for order in orders:
        requested_delivery = order.delivery_window.date - timedelta(days=1)
        for item in order.items:
            vendor_id, vendor_name = VENDOR_BY_CATEGORY.get(item.category, ("vendor_999", "General Goods Hub"))
            grouped[(vendor_id, vendor_name, requested_delivery)].append(
                VendorFeedItem(
                    order_id=order.order_id,
                    sku=f"{item.category[:3].upper()}-{item.item_id.upper()}",
                    name=item.name,
                    quantity=item.quantity,
                    unit=item.unit,
                    unit_price=PRICE_BY_CATEGORY.get(item.category, 4.99),
                )
            )

    feeds: list[VendorFeed] = []
    for index, ((vendor_id, vendor_name, requested_delivery), items) in enumerate(grouped.items(), start=1):
        feeds.append(
            VendorFeed(
                feed_id=f"vsf_{index:03d}",
                vendor_id=vendor_id,
                vendor_name=vendor_name,
                requested_delivery=requested_delivery,
                items=items,
            )
        )
    return feeds
