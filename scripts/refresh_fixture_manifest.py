#!/usr/bin/env python3
"""Refresh data/fixtures/manifest.json expected metrics from current audit math."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.schemas import DealerWorksheet  # noqa: E402
from core.guardrail_clamper import run_full_audit  # noqa: E402

FIXTURES = ROOT / "data" / "fixtures"
DESCRIPTIONS = {
    "ca_camry_worksheet.json": "Canonical CA Camry — ceramic + nitrogen junk (YourNextCar demo alignment)",
    "fl_accord_junk_heavy.json": "FL Accord — market adjustment + excessive doc fee",
    "tx_f150_doc_excess.json": "TX truck — doc over $150 cap + wheel package",
    "wa_outback_clean.json": "WA Subaru — statutory doc only, minimal junk",
    "ca_camry_doc_over_cap.json": "CA Camry — $249 doc fee triggers cap trim",
}


def main() -> None:
    cases = []
    for path in sorted(FIXTURES.glob("*.json")):
        if path.name == "manifest.json":
            continue
        body = json.loads(path.read_text(encoding="utf-8"))
        audit = run_full_audit(
            DealerWorksheet.model_validate(body["worksheet"]),
            aggression_discount=body.get("aggression_discount", 0.03),
            vehicle_segment=body.get("vehicle_segment", "mainstream"),
        )
        cases.append(
            {
                "file": path.name,
                "description": DESCRIPTIONS.get(path.name, ""),
                "expected": {
                    "min_junk_fees": audit.total_junk_fees,
                    "max_junk_fees": audit.total_junk_fees,
                    "min_target_counter_otd": audit.target_counter_otd,
                    "max_target_counter_otd": audit.target_counter_otd,
                    "min_projected_savings": audit.projected_customer_savings,
                    "max_projected_savings": audit.projected_customer_savings,
                    "savings_summary_contains": ["synthetic", "Illustrative"],
                },
            }
        )
    out = FIXTURES / "manifest.json"
    out.write_text(json.dumps({"version": 1, "cases": cases}, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out} ({len(cases)} cases)")


if __name__ == "__main__":
    main()