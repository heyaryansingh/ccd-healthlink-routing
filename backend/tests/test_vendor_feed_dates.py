"""Each vendor feed asks for delivery the day before its own orders go out."""

from datetime import date

from models import GroceryListInput
from pipeline import create_order_from_grocery_list
from transformers import build_vendor_feeds

from .test_api import sample_order_payload


def _order(order_id, day):
    payload = sample_order_payload()
    payload["delivery_window"]["date"] = str(day)
    return create_order_from_grocery_list(order_id, GroceryListInput.model_validate(payload))


def test_orders_for_different_days_get_their_own_feed():
    feeds = build_vendor_feeds(
        [_order("a", date(2025, 3, 20)), _order("b", date(2025, 3, 28)), _order("c", date(2025, 3, 20))]
    )
    assert {f.requested_delivery: [i.order_id for i in f.items] for f in feeds} == {
        date(2025, 3, 19): ["a", "c"],
        date(2025, 3, 27): ["b"],
    }
    assert len({f.feed_id for f in feeds}) == 2
