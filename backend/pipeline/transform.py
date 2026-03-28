"""Transform stage."""

from __future__ import annotations

from models import Manifest, Order, PickList, VendorFeed
from transformers import build_manifest, build_picklist, build_vendor_feeds


def generate_exports_for_orders(orders: list[Order]) -> tuple[list[VendorFeed], PickList, Manifest]:
    return build_vendor_feeds(orders), build_picklist(orders), build_manifest(orders)
