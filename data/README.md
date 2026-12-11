# Synthetic fee data

All training, EDA, and portfolio demos use **generated worksheets only**—no customer PII, no dealer feeds.

## What's here

| Artifact | Purpose |
|----------|---------|
| `fixtures/*.json` | **Iter 3** synthetic worksheets + `manifest.json` for `/audit` CI smoke |
| (generated at EDA time) | Fee rows embedded in `scripts/eda_synthetic_fees.py` |
| `reports/eda_summary.md` | Human-readable EDA output (committed after running the script) |
| `core/parser.py` | `mock_worksheet_from_fixture()` for tests and Streamlit |

## Schema (worksheet line item)

Each fee line matches `FeeItem` in `app/schemas.py`:

| Field | Type | Notes |
|-------|------|-------|
| `name` | string | Dealer worksheet label |
| `amount` | float | Quoted dollars |
| `category` | enum | `GOV_TAX_REG`, `DOC_FEE`, `DEALER_ADDON`, `MARKET_ADJUSTMENT` |
| `is_removable` | bool | Set by auditor |
| `recommended_amount` | float | Post-audit clamp (often `0` for junk) |

Worksheets add vehicle fields (`year`, `make`, `model`, `msrp`, `dealer_offered_price`, `state`, `quoted_otd`).

## Regenerate EDA

From the repo root:

```bash
python scripts/eda_synthetic_fees.py
```

Writes **`reports/eda_summary.md`** (fee-type counts, junk vs statutory doc excess, savings distribution on 500 seeded synthetic deals).

## Privacy

- Do not commit real buyer worksheets, VINs, or finance office scans.
- Optional `GEMINI_API_KEY` parsing is server-side only; demo keys never belong in static GH Pages assets.