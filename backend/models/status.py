"""Validation and status event models."""

from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel, Field

from .order import OrderStatus
from .rules import RuleSeverity


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class ValidationIssue(BaseModel):
    rule_id: str | None = None
    code: str
    message: str
    severity: RuleSeverity = RuleSeverity.ERROR
    item_id: str | None = None


class ValidationResult(BaseModel):
    status: str
    issues: list[ValidationIssue] = Field(default_factory=list)
    substitutions_suggested: list[dict] = Field(default_factory=list)
    validated_at: datetime = Field(default_factory=utc_now)


class StatusEvent(BaseModel):
    event_id: str
    order_id: str
    timestamp: datetime = Field(default_factory=utc_now)
    status: OrderStatus
    previous_status: OrderStatus | None = None
    updated_by: str
    notes: str | None = None
