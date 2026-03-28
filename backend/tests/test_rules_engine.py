"""Rules engine tests."""

from datetime import datetime, time, timezone

from models import Address, Customer, DeliveryWindow, GroceryListInput, Item
from rules import RulesEngine, default_rules


def make_input(item_name: str, quantity: float = 2, allergies: list[str] | None = None):
    return GroceryListInput(
        grocery_list_id="gl_test",
        customer=Customer(
            customer_id="cust_1",
            name="Jane Doe",
            allergies=allergies or [],
            dietary_preferences=["low-sodium"],
            delivery_address=Address(street="123 Main St", city="Oakland", state="CA", zip="94612"),
        ),
        items=[Item(item_id="item_1", name=item_name, category="protein", quantity=quantity, unit="lb")],
        delivery_window=DeliveryWindow(
            date=datetime(2025, 3, 28, tzinfo=timezone.utc).date(),
            time_start=time(14, 0),
            time_end=time(18, 0),
        ),
        created_at=datetime(2025, 3, 27, 19, 0, tzinfo=timezone.utc),
    )


def test_rules_engine_blocks_allergy_conflicts():
    result = RulesEngine(default_rules()).evaluate(make_input("Peanut Salmon Mix", allergies=["peanuts"]))
    assert result.status == "failed"
    assert any(issue.code == "blocked_item" for issue in result.issues)


def test_rules_engine_enforces_quantity_limit():
    result = RulesEngine(default_rules()).evaluate(make_input("Salmon Fillet", quantity=12))
    assert any(issue.code == "quantity_limit_exceeded" for issue in result.issues)


def test_rules_engine_emits_cutoff_warning():
    result = RulesEngine(default_rules()).evaluate(make_input("Salmon Fillet"))
    assert any(issue.code == "cutoff_warning" for issue in result.issues)
