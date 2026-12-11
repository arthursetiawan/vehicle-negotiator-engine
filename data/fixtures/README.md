# Synthetic worksheet fixtures (iter 3)

Committed **`POST /audit`** bodies for CI and local smoke. All data is fictional.

| File | Story |
|------|--------|
| `ca_camry_worksheet.json` | Canonical CA Camry — ceramic + nitrogen junk; aligns with [YourNextCar](https://arthursetiawan.github.io/demos/yournextcar/) narrative |
| `ca_camry_doc_over_cap.json` | Same vehicle with $249 doc fee (CA $85 cap) |
| `fl_accord_junk_heavy.json` | FL Accord — market adjustment + $1,195 excessive doc |
| `tx_f150_doc_excess.json` | TX F-150 — doc over $150 cap + wheel package |
| `wa_outback_clean.json` | WA Subaru — statutory fees only |

`manifest.json` pins expected junk totals, counter OTD, savings, and `savings_summary` substrings for GitHub Actions.

## Run locally

```bash
pytest -q tests/test_fixture_audit_smoke.py
# or
python scripts/smoke_audit_fixtures.py
```

## Regenerate manifest after editing a worksheet

```bash
python scripts/refresh_fixture_manifest.py
```