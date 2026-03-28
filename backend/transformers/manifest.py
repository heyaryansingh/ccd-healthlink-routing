"""Delivery manifest transformer."""

from __future__ import annotations

from models import Manifest, ManifestStop, Order


def build_manifest(orders: list[Order]) -> Manifest:
    stops = []
    for index, order in enumerate(sorted(orders, key=lambda item: item.customer.delivery_address.zip), start=1):
        stops.append(
            ManifestStop(
                stop=index,
                order_id=order.order_id,
                customer_name=order.customer.name,
                address=order.customer.delivery_address.formatted(),
                delivery_window=order.delivery_window.display(),
                package_count=max(1, len(order.items)),
                special_instructions=order.items[0].notes if order.items and order.items[0].notes else None,
                contact_phone=order.customer.contact_phone,
            )
        )
    return Manifest(manifest_id="man_001", stops=stops)
