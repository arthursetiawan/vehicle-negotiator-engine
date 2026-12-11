"""
Smoke `/audit` against committed JSON fixtures (iter 3 CI gate).

Loads `data/fixtures/manifest.json` expectations and posts each case via TestClient.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api import app

FIXTURES = Path(__file__).resolve().parents[1] / "data" / "fixtures"
MANIFEST = FIXTURES / "manifest.json"

client = TestClient(app)


def _load_manifest() -> list[dict]:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return data["cases"]


@pytest.mark.parametrize("case", _load_manifest(), ids=lambda c: c["file"])
def test_audit_fixture_smoke(case: dict) -> None:
    body = json.loads((FIXTURES / case["file"]).read_text(encoding="utf-8"))
    response = client.post("/audit", json=body)
    assert response.status_code == 200, response.text
    audit = response.json()

    exp = case["expected"]
    assert exp["min_junk_fees"] <= audit["total_junk_fees"] <= exp["max_junk_fees"]
    assert (
        exp["min_target_counter_otd"]
        <= audit["target_counter_otd"]
        <= exp["max_target_counter_otd"]
    )
    assert audit["target_counter_otd"] >= audit["dealer_invoice_floor"]
    assert (
        exp["min_projected_savings"]
        <= audit["projected_customer_savings"]
        <= exp["max_projected_savings"]
    )

    summary = audit["savings_summary"].lower()
    for needle in exp["savings_summary_contains"]:
        assert needle.lower() in summary


def test_fixture_pack_has_minimum_cases() -> None:
    cases = _load_manifest()
    assert len(cases) >= 5, "iter 3 ships a multi-state worksheet pack"