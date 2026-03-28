"""Rule management endpoints."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from models import GroceryListInput, Rule
from rules import RulesEngine, default_rules
from services import get_repository

router = APIRouter()


@router.get("")
def get_rules():
    return {"rules": get_repository().list_rules()}


@router.post("")
def create_rule(rule: Rule):
    repo = get_repository()
    repo.save_rule(rule.model_dump(mode="json"))
    return rule


@router.get("/{rule_id}")
def get_rule(rule_id: str):
    rule = get_repository().get_rule(rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail=f"Rule {rule_id} not found")
    return rule


@router.put("/{rule_id}")
def update_rule(rule_id: str, payload: Rule):
    repo = get_repository()
    existing = repo.get_rule(rule_id)
    if not existing:
        raise HTTPException(status_code=404, detail=f"Rule {rule_id} not found")
    updated = payload.model_copy(update={"rule_id": rule_id, "updated_at": datetime.now(timezone.utc)})
    repo.save_rule(updated.model_dump(mode="json"))
    return updated


@router.delete("/{rule_id}")
def deactivate_rule(rule_id: str):
    repo = get_repository()
    existing = repo.get_rule(rule_id)
    if not existing:
        raise HTTPException(status_code=404, detail=f"Rule {rule_id} not found")
    existing["active"] = False
    existing["updated_at"] = datetime.now(timezone.utc).isoformat()
    repo.save_rule(existing)
    return {"rule_id": rule_id, "active": False}


@router.post("/seed")
def seed_rules():
    repo = get_repository()
    seeded = []
    for rule in default_rules():
        repo.save_rule(rule.model_dump(mode="json"))
        seeded.append(rule)
    return {"count": len(seeded), "rules": seeded}


@router.post("/{rule_id}/test")
def test_rule(rule_id: str, payload: GroceryListInput):
    repo = get_repository()
    raw = repo.get_rule(rule_id)
    if not raw:
        raise HTTPException(status_code=404, detail=f"Rule {rule_id} not found")
    result = RulesEngine([Rule.model_validate(raw)]).evaluate(payload)
    return result
