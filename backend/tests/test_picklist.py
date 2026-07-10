"""Tests for transformers.picklist.build_picklist."""

from datetime import date, time

import pytest

from models import Address, Customer, DeliveryWindow, Item, Order
from transformers.picklist import BIN_BY_CATEGORY, build_picklist


def make_order(order_id, delivery_date, categories, allergies=None):
    customer = Customer(
        customer_id=f"cust-{order_id}",
        name=f"Customer {order_id}",
        allergies=allergies or [],
        delivery_address=Address(street="1 Main St", city="Springfield", state="IL", zip="62701"),
    )
    items = [
        Item(item_id=f"item-{i}", name=f"Item {i}", category=cat, quantity=1, unit="ea")
        for i, cat in enumerate(categories)
    ]
    return Order(
        order_id=order_id,
        grocery_list_id=f"gl-{order_id}",
        customer=customer,
        items=items,
        delivery_window=DeliveryWindow(date=delivery_date, time_start=time(9, 0), time_end=time(11, 0)),
    )


class TestBuildPicklist:
    def test_orders_prioritized_by_delivery_date(self):
        later = make_order("o1", date(2026, 7, 15), ["produce"])
        earlier = make_order("o2", date(2026, 7, 10), ["produce"])
        picklist = build_picklist([later, earlier])
        assert [o.order_id for o in picklist.orders] == ["o2", "o1"]
        assert picklist.orders[0].priority == 1
        assert picklist.orders[1].priority == 2

    def test_bin_location_from_known_category(self):
        order = make_order("o1", date(2026, 7, 10), ["produce"])
        picklist = build_picklist([order])
        assert picklist.orders[0].items[0].bin_location == BIN_BY_CATEGORY["produce"]

    def test_unknown_category_falls_back_to_default_bin(self):
        order = make_order("o1", date(2026, 7, 10), ["frozen"])
        picklist = build_picklist([order])
        assert picklist.orders[0].items[0].bin_location == "Z-00-0"

    def test_sku_built_from_category_prefix_and_item_id(self):
        order = make_order("o1", date(2026, 7, 10), ["dairy"])
        picklist = build_picklist([order])
        assert picklist.orders[0].items[0].sku == "DAI-ITEM-0"

    def test_protein_items_get_refrigeration_note(self):
        order = make_order("o1", date(2026, 7, 10), ["protein"])
        picklist = build_picklist([order])
        assert picklist.orders[0].special_instructions == "Keep refrigerated"

    def test_no_protein_items_leaves_instructions_none(self):
        order = make_order("o1", date(2026, 7, 10), ["produce"])
        picklist = build_picklist([order])
        assert picklist.orders[0].special_instructions is None

    def test_allergy_alerts_propagated_from_customer(self):
        order = make_order("o1", date(2026, 7, 10), ["produce"], allergies=["peanuts"])
        picklist = build_picklist([order])
        assert picklist.orders[0].allergy_alerts == ["peanuts"]

    def test_empty_order_list_returns_empty_picklist(self):
        picklist = build_picklist([])
        assert picklist.orders == []
