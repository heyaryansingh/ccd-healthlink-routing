"""Rules engine models."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import StrEnum

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class RuleType(StrEnum):
    ALLERGY_EXCLUSION = "allergy_exclusion"
    QUANTITY_LIMIT = "quantity_limit"
    SUBSTITUTION = "substitution"
    CUTOFF_TIME = "cutoff_time"
    VENDOR_PREFERENCE = "vendor_preference"
    DELIVERY_ZONE = "delivery_zone"
    DIETARY_FLAG = "dietary_flag"


class RuleSeverity(StrEnum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class RuleCondition(BaseModel):
    field: str
    operator: str
    value: str | int | float | bool | list[str]


class RuleAction(BaseModel):
    action_type: str
    target: str | None = None
    value: str | int | float | bool | list[str] | dict | None = None
    severity: RuleSeverity = RuleSeverity.ERROR
    message: str | None = None


class Rule(BaseModel):
    rule_id: str
    name: str
    description: str = ""
    rule_type: RuleType
    active: bool = True
    priority: int = 0
    conditions: list[RuleCondition] = Field(default_factory=list)
    actions: list[RuleAction] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
