"""Export formatting helpers."""

from __future__ import annotations

from models import Manifest, PickList, VendorFeed
from transformers import to_csv


def vendor_feed_rows(feeds: list[VendorFeed]) -> list[dict]:
    rows: list[dict] = []
    for feed in feeds:
        for item in feed.items:
            rows.append(
                {
                    "feed_id": feed.feed_id,
                    "vendor_id": feed.vendor_id,
                    "vendor_name": feed.vendor_name,
                    "order_id": item.order_id,
                    "sku": item.sku,
                    "item_name": item.name,
                    "quantity": item.quantity,
                    "unit": item.unit,
                    "unit_price": item.unit_price,
                    "total_price": item.total_price,
                    "requested_delivery": str(feed.requested_delivery),
                }
            )
    return rows


def picklist_rows(picklist: PickList) -> list[dict]:
    rows: list[dict] = []
    for order in picklist.orders:
        for item in order.items:
            rows.append(
                {
                    "picklist_id": picklist.picklist_id,
                    "order_id": order.order_id,
                    "customer_name": order.customer_name,
                    "priority": order.priority,
                    "bin_location": item.bin_location,
                    "sku": item.sku,
                    "item_name": item.name,
                    "quantity": item.quantity,
                    "unit": item.unit,
                    "allergy_alerts": ",".join(order.allergy_alerts),
                }
            )
    return rows


def manifest_rows(manifest: Manifest) -> list[dict]:
    return [
        {
            "manifest_id": manifest.manifest_id,
            "stop": stop.stop,
            "order_id": stop.order_id,
            "customer_name": stop.customer_name,
            "address": stop.address,
            "delivery_window": stop.delivery_window,
            "package_count": stop.package_count,
            "contact_phone": stop.contact_phone or "",
        }
        for stop in manifest.stops
    ]


def exports_to_csv(feeds: list[VendorFeed], picklist: PickList, manifest: Manifest) -> dict[str, str]:
    return {
        "vendor_feeds": to_csv(vendor_feed_rows(feeds)),
        "picklist": to_csv(picklist_rows(picklist)),
        "manifest": to_csv(manifest_rows(manifest)),
    }
