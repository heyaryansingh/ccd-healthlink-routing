"""Model tests."""

from datetime import date, time

from models import (
    Address,
    Customer,
    DeliveryWindow,
    GroceryListInput,
    Item,
    Manifest,
    ManifestStop,
    PickList,
    PickListOrder,
    Rule,
    RuleAction,
    RuleCondition,
    RuleType,
    VendorFeed,
    VendorFeedItem,
)


def test_customer_model_round_trip():
    customer = Customer(
        customer_id="cust_123",
        name="Jane Doe",
        allergies=["peanuts"],
        dietary_preferences=["low-sodium"],
        delivery_address=Address(street="123 Main St", city="Oakland", state="CA", zip="94612"),
    )
    assert customer.delivery_address.formatted() == "123 Main St, Oakland, CA 94612"


def test_order_input_model_creation():
    grocery_list = GroceryListInput(
        grocery_list_id="gl_123",
        customer=Customer(
            customer_id="cust_123",
            name="Jane Doe",
            delivery_address=Address(street="123 Main St", city="Oakland", state="CA", zip="94612"),
        ),
        items=[Item(item_id="item_1", name="Salmon Fillet", category="protein", quantity=2, unit="lb")],
        delivery_window=DeliveryWindow(date=date(2025, 3, 28), time_start=time(14, 0), time_end=time(18, 0)),
    )
    assert grocery_list.items[0].name == "Salmon Fillet"


def test_export_models_compute_totals():
    feed = VendorFeed(
        feed_id="vsf_001",
        vendor_id="vendor_101",
        vendor_name="Ocean Ranch Proteins",
        requested_delivery=date(2025, 3, 27),
        items=[
            VendorFeedItem(
                order_id="ord_1",
                sku="PRO-ITEM1",
                name="Salmon Fillet",
                quantity=2,
                unit="lb",
                unit_price=12.99,
            )
        ],
    )
    assert feed.total_items == 1
    assert feed.total_value == 25.98


def test_picklist_and_manifest_models():
    picklist = PickList(
        picklist_id="pkl_001",
        orders=[PickListOrder(order_id="ord_1", customer_name="Jane Doe", priority=1)],
    )
    manifest = Manifest(
        manifest_id="man_001",
        stops=[
            ManifestStop(
                stop=1,
                order_id="ord_1",
                customer_name="Jane Doe",
                address="123 Main St, Oakland, CA 94612",
                delivery_window="14:00-18:00",
                package_count=2,
            )
        ],
    )
    assert picklist.total_orders == 1
    assert manifest.total_stops == 1


def test_rule_model_creation():
    rule = Rule(
        rule_id="rule_001",
        name="Peanut Allergy Block",
        rule_type=RuleType.ALLERGY_EXCLUSION,
        conditions=[RuleCondition(field="customer.allergies", operator="contains", value="peanuts")],
        actions=[RuleAction(action_type="block_contains", target="peanut")],
        priority=100,
    )
    assert rule.rule_type == RuleType.ALLERGY_EXCLUSION
