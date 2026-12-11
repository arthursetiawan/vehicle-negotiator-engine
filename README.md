# vehicle-negotiator-engine

**Dealer-Counter AI** — analytical core for consumer automotive deal negotiation.

Ingest dirty dealer worksheets, fuzzy-classify junk fees vs mandatory government fees, clamp counter-offers to an estimated invoice/holdback floor, and emit an anti-deflection remote-purchase script.

---

## Charter

| | |
|---|---|
| **Business idea** | Help buyers audit dealer worksheets on **synthetic/open data**: strip junk fees, respect statutory doc-fee caps, and never counter below an estimated invoice floor. |
| **North star** | Production-shaped **FastAPI** (`POST /audit`, `POST /parse-and-audit`) with **pytest** spec cases recruiters can run in one command. |
| **Primary demo (UX)** | [YourNextCar mock](https://arthursetiawan.github.io/demos/yournextcar/) on Arthur’s portfolio — static UX today; see [docs/demo-api-integration.md](docs/demo-api-integration.md) to call this API later. |
| **Core loop** | `parser` → `fee_auditor` → `guardrail_clamper` (+ scripts), orchestrated in `core/pipeline.py`. |
| **Non-goals** | Live dealer integrations, PII/OCR on real customer deals, guaranteed statutory accuracy in all jurisdictions, pretending the GH Pages mock is already wired to prod. |
| **Stack (defensible)** | Python 3.11+, FastAPI, Pydantic v2, rapidfuzz; optional Gemini multimodal parse when `GEMINI_API_KEY` is set. |

**Program context:** Part of Arthur’s public automotive + marketplace ML portfolio ([repo program registry](https://github.com/arthursetiawan/arthursetiawan.github.io) in the portfolio Project).

---

## Business outcome (iter 2)

Buyers overpay opaque **junk fees** on dealer worksheets. This engine:

1. **Classifies** add-ons vs statutory doc/gov lines ([EDA](reports/eda_summary.md), [problem brief](docs/problem.md)).
2. **Quantifies** removable dollars and clamps a counter OTD above an estimated invoice floor.
3. **Speaks customer language** via `savings_summary` on every audit response—ready for the [YourNextCar demo](docs/demo-api-integration.md) paste-text hook.

On the canonical CA Camry fixture, the API typically surfaces **~$2,890** in junk fees and a positive **`projected_customer_savings`** vs quoted OTD (run `pytest -q` or `POST /parse-and-audit` locally). Figures are **synthetic**; see [data/README.md](data/README.md).

## Portfolio demo ↔ API contract (iter 3)

| Surface | URL / artifact | Contract |
|---------|----------------|----------|
| **UX mock** | [demos/yournextcar/](https://arthursetiawan.github.io/demos/yournextcar/) on Arthur’s GitHub Pages | Static shopper UI today—no API calls in-page |
| **This engine** | `POST /audit`, `POST /parse-and-audit` | `NegotiationAudit` JSON ([schemas](app/schemas.py)); map `savings_summary` → hero blurb |
| **Fixture pack** | [data/fixtures/](data/fixtures/) | Same JSON bodies CI smokes in [audit-smoke.yml](.github/workflows/audit-smoke.yml) |
| **Integration guide** | [docs/demo-api-integration.md](docs/demo-api-integration.md) | `fetch` examples, field mapping, deploy notes |

Recruiters: `pytest -q tests/test_fixture_audit_smoke.py` or `python scripts/smoke_audit_fixtures.py` replays the fixed cases without starting uvicorn.

---

## Layout

```text
core/
  parser.py              # Gemini multimodal (or offline stub / text heuristic)
  fee_auditor.py         # rapidfuzz junk-fee classifier
  statutory_rules.py     # state doc-fee caps + tax helpers
  elasticity.py          # invoice / holdback / acceptance score
  guardrail_clamper.py   # clamped OTD counter math
  script_generator.py    # anti-deflection email + tactical plan
  pipeline.py            # canonical parse → audit → clamp entry points
app/
  schemas.py             # Pydantic v2 domain models
  api.py                 # FastAPI (/health, /audit, /parse, /parse-and-audit)
web/
  streamlit_app.py       # minimal audit portal
docs/
  problem.md               # customer pain + success metrics
  demo-api-integration.md  # how YourNextCar demo can call the API
data/
  README.md                # synthetic schema + EDA command
  fixtures/                # committed POST /audit JSON + manifest (CI smoke)
scripts/
  eda_synthetic_fees.py    # fee distribution EDA → reports/
reports/
  eda_summary.md           # committed EDA output (regen via script)
tests/
  test_fee_auditor.py
  test_guardrails.py
  test_audit.py          # spec verification cases
  test_pipeline.py       # end-to-end loop
  test_api.py            # FastAPI smoke tests
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Optional Gemini parser:

```bash
pip install google-generativeai
export GEMINI_API_KEY=...
```

Without a key, `/parse` and the Streamlit fixture path use a deterministic stub.

## Run tests

```bash
pytest -q
```

## Run API

```bash
uvicorn app.api:app --reload --port 8000
```

- `GET /health`
- `POST /audit` — body: `{ "worksheet": { ... }, "aggression_discount": 0.03, "vehicle_segment": "mainstream" }`
- `POST /parse` — body: `{ "text_blob": "...", "state_hint": "CA" }` (or `image_base64` with Gemini key)
- `POST /parse-and-audit` — same body as `/parse` plus optional `aggression_discount` / `vehicle_segment`

### Wire the portfolio demo (later)

See **[docs/demo-api-integration.md](docs/demo-api-integration.md)** for `fetch` examples, field mapping into the YourNextCar UI, and deploy notes (API host vs static GH Pages).

## Run Streamlit

```bash
streamlit run web/streamlit_app.py
```

## Statutory notes (v0)

| State | Doc fee rule |
|-------|----------------|
| CA | Cap **$85** |
| WA | Cap **$200** |
| TX | Cap **$150** |
| Uncapped (e.g. FL, VA) | Flag any doc fee **>$399** as *Excessive / High-Negotiation Target* |

Tax rates in `statutory_rules.py` are planning approximations (state-level only). County/city tables are a follow-up.

## License

Proprietary — all rights reserved unless otherwise noted by the owner.