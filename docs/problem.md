# Problem brief: dealer worksheet junk fees

## Customer

**Car buyers** closing a purchase at a franchise dealer—often exhausted after test drives, trade-in math, and finance office pressure.

## Pain

Dealer worksheets bundle **mandatory government charges** with **optional add-ons** and **inflated documentation fees**. Buyers rarely know which lines are negotiable, which are capped by state law, or how far they can counter without walking away. Overpaying $1,500–$5,000 in “packing” fees is common on synthetic portfolio fixtures and widely reported in consumer advocacy literature.

## Business outcome

| Metric | Definition | Iter 2 target (synthetic) |
|--------|------------|---------------------------|
| **$ saved vs quoted OTD** | `quoted_otd − target_counter_otd` after junk strip + clamp | Surface in API `savings_summary` + demo hook |
| **Junk fee capture rate** | Share of removable add-ons correctly zeroed | 100% on spec red-flag terms (rapidfuzz > 65) |
| **Floor respect rate** | Counter vehicle price ≥ estimated invoice/holdback | 100% on pytest spec cases |
| **Time to audit** | Paste or fixture → structured audit | < 1 s local API (no Gemini) |

## Success (recruiter-visible)

1. **Problem** — this doc.
2. **EDA** — `scripts/eda_synthetic_fees.py` → `reports/eda_summary.md` (fee-type mix, junk vs statutory).
3. **Deploy hook** — `POST /parse-and-audit` returns plain-language `savings_summary` for the YourNextCar demo ([demo API integration](demo-api-integration.md)).

## Non-goals (v0)

- County-level tax tables, lender payoff integrations, or OCR on real customer PII.
- Legal advice; all figures are **synthetic or user-pasted demo data**.

## Data stance

Synthetic worksheets only—see [data/README.md](../data/README.md). No live dealer feeds.