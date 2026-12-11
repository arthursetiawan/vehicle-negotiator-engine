#!/usr/bin/env python3
"""Run `/audit` smoke on every JSON case under data/fixtures/ (no pytest required)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient  # noqa: E402

from app.api import app  # noqa: E402

FIXTURES = ROOT / "data" / "fixtures"
MANIFEST = FIXTURES / "manifest.json"


def main() -> int:
    cases = json.loads(MANIFEST.read_text(encoding="utf-8"))["cases"]
    client = TestClient(app)
    failures = 0
    for case in cases:
        body = json.loads((FIXTURES / case["file"]).read_text(encoding="utf-8"))
        response = client.post("/audit", json=body)
        if response.status_code != 200:
            print(f"FAIL {case['file']}: HTTP {response.status_code}", file=sys.stderr)
            failures += 1
            continue
        audit = response.json()
        exp = case["expected"]
        ok = True
        if not (exp["min_junk_fees"] <= audit["total_junk_fees"] <= exp["max_junk_fees"]):
            ok = False
        if audit["target_counter_otd"] < audit["dealer_invoice_floor"]:
            ok = False
        if not all(n.lower() in audit["savings_summary"].lower() for n in exp["savings_summary_contains"]):
            ok = False
        status = "ok" if ok else "FAIL"
        print(
            f"{status} {case['file']} junk=${audit['total_junk_fees']:,.2f} "
            f"target_otd=${audit['target_counter_otd']:,.2f} "
            f"savings=${audit['projected_customer_savings']:,.2f}"
        )
        if not ok:
            failures += 1
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())