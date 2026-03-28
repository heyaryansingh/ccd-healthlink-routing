"""Pick list transformer."""

from __future__ import annotations

from models import Order, PickList, PickListItem, PickListOrder

BIN_BY_CATEGORY = {
    "produce": "A-10-1",
    "protein": "C-22-4",
    "dairy": "B-07-2",
}


def build_picklist(orders: list[Order]) -> PickList:
    pick_orders: list[PickListOrder] = []
    for priority, order in enumerate(sorted(orders, key=lambda item: item.delivery_window.date), start=1):
        pick_items = [
            PickListItem(
                bin_location=BIN_BY_CATEGORY.get(item.category, "Z-00-0"),
                sku=f"{item.category[:3].upper()}-{item.item_id.upper()}",
                name=item.name,
                quantity=item.quantity,
                unit=item.unit,
            )
            for item in order.items
        ]
        pick_orders.append(
            PickListOrder(
                order_id=order.order_id,
                customer_name=order.customer.name,
                priority=priority,
                items=pick_items,
                special_instructions="Keep refrigerated" if any(i.category == "protein" for i in order.items) else None,
                allergy_alerts=order.customer.allergies,
            )
        )
    return PickList(picklist_id="pkl_001", orders=pick_orders)
