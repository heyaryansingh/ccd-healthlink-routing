"""Repository abstraction with an in-memory implementation for local MVP use."""

from __future__ import annotations

from collections import defaultdict
from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any

from config import get_settings


@dataclass
class FirebaseService:
    """Firebase-compatible in-memory repository.

    The implementation keeps the storage contract simple so it can be replaced by
    Firestore/Storage integration without changing the API or pipeline code.
    """

    orders: dict[str, dict[str, Any]] = field(default_factory=dict)
    rules: dict[str, dict[str, Any]] = field(default_factory=dict)
    status_events: dict[str, list[dict[str, Any]]] = field(default_factory=lambda: defaultdict(list))
    exports: dict[str, Any] = field(
        default_factory=lambda: {"vendor_feeds": {}, "picklists": {}, "manifests": {}}
    )

    def reset(self) -> None:
        self.orders.clear()
        self.rules.clear()
        self.status_events.clear()
        self.exports = {"vendor_feeds": {}, "picklists": {}, "manifests": {}}

    def save_order(self, order: dict[str, Any]) -> dict[str, Any]:
        self.orders[order["order_id"]] = deepcopy(order)
        return deepcopy(order)

    def get_order(self, order_id: str) -> dict[str, Any] | None:
        order = self.orders.get(order_id)
        return deepcopy(order) if order else None

    def list_orders(self) -> list[dict[str, Any]]:
        return [deepcopy(order) for order in self.orders.values()]

    def save_rule(self, rule: dict[str, Any]) -> dict[str, Any]:
        self.rules[rule["rule_id"]] = deepcopy(rule)
        return deepcopy(rule)

    def get_rule(self, rule_id: str) -> dict[str, Any] | None:
        rule = self.rules.get(rule_id)
        return deepcopy(rule) if rule else None

    def list_rules(self) -> list[dict[str, Any]]:
        return sorted(
            (deepcopy(rule) for rule in self.rules.values()),
            key=lambda rule: rule["priority"],
            reverse=True,
        )

    def save_status_event(self, event: dict[str, Any]) -> dict[str, Any]:
        self.status_events[event["order_id"]].append(deepcopy(event))
        return deepcopy(event)

    def list_status_events(self, order_id: str) -> list[dict[str, Any]]:
        return [deepcopy(event) for event in self.status_events.get(order_id, [])]

    def save_export(self, export_type: str, export_id: str, data: dict[str, Any]) -> dict[str, Any]:
        self.exports[export_type][export_id] = deepcopy(data)
        return deepcopy(data)

    def get_export(self, export_type: str, export_id: str) -> dict[str, Any] | None:
        export = self.exports.get(export_type, {}).get(export_id)
        return deepcopy(export) if export else None

    def list_exports(self, export_type: str) -> list[dict[str, Any]]:
        return [deepcopy(item) for item in self.exports.get(export_type, {}).values()]


_repository = FirebaseService()


def get_repository() -> FirebaseService:
    settings = get_settings()
    if settings.firebase_emulator_host:
        return _repository
    return _repository
