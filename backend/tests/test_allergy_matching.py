"""Allergy rules must catch the ways people write an allergy."""

import pytest

from rules.conditions import evaluate_condition


def _contains(entries, term):
    context = {"customer": {"allergies": entries}}
    return evaluate_condition(context, "customer.allergies", "contains", term)


@pytest.mark.parametrize(
    "entry", ["peanuts", "Peanut", " PEANUTS ", "Severe peanut allergy", "peanuts, shellfish"]
)
def test_peanut_rule_matches_free_text(entry):
    assert _contains(["dairy", entry], "peanuts")


@pytest.mark.parametrize(
    "entry,term",
    [("peanuts", "nuts"), ("shellfish", "fish"), ("dairy-free", "dairy"), ("", "peanuts")],
)
def test_other_entries_do_not_match(entry, term):
    assert not _contains([entry], term)


def test_hyphenation_is_ignored():
    assert _contains(["Low Sodium"], "low-sodium")
