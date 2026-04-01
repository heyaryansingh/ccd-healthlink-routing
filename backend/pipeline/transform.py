"""Transform stage for order processing pipeline.

This module handles the transformation of validated orders into export formats
including vendor feeds, pick lists, and manifests for fulfillment operations.
"""

from __future__ import annotations

from models import Manifest, Order, PickList, VendorFeed
from transformers import build_manifest, build_picklist, build_vendor_feeds


def generate_exports_for_orders(orders: list[Order]) -> tuple[list[VendorFeed], PickList, Manifest]:
    """Generate all export documents for a batch of orders.

    Transforms validated orders into the three export formats needed for
    fulfillment: vendor feeds for suppliers, pick lists for warehouse staff,
    and manifests for delivery tracking.

    Args:
        orders: List of validated Order objects ready for fulfillment.

    Returns:
        A tuple containing:
            - list[VendorFeed]: Feed documents for each vendor/supplier
            - PickList: Consolidated picking instructions for warehouse
            - Manifest: Delivery manifest with routing information
    """
    return build_vendor_feeds(orders), build_picklist(orders), build_manifest(orders)
