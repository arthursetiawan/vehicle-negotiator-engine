# YourNextCar demo → Dealer-Counter API

The portfolio UX mock lives at [YourNextCar](https://arthursetiawan.github.io/demos/yournextcar/). The evaluation engine lives in this repo (`vehicle-negotiator-engine`). Today the demo is static HTML/JS; this note describes how to wire it to the live API later without changing the product story.

## Recommended integration shape

| Phase | Demo behavior | API |
|-------|----------------|-----|
| **Now** | Synthetic worksheet cards, hard-coded savings copy | None (recruiter can run repo locally) |
| **Next** | Paste dealer quote text → show clamped OTD + junk total | `POST /parse-and-audit` |
| **Later** | Upload worksheet photo | Same endpoint with `image_base64` + `GEMINI_API_KEY` on server |

Keep CORS wide on the API (`app/api.py` already allows `*`) or front the API with a same-origin reverse proxy on GitHub Pages (e.g. Cloudflare Worker or Fly.io) so the browser never holds secrets.

## Example: paste-text flow from static demo JS

```javascript
const API_BASE = "https://dealer-counter.example.com"; // deploy target — not GH Pages

async function auditPastedQuote(text, state) {
  const res = await fetch(`${API_BASE}/parse-and-audit`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      text_blob: text,
      state_hint: state,
      aggression_discount: 0.03,
      vehicle_segment: "mainstream",
    }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}
```

Map response fields into the demo UI:

| `NegotiationAudit` field | Demo slot |
|--------------------------|-----------|
| `savings_summary` | **Hero blurb** — plain-language hook + synthetic disclaimer |
| `total_junk_fees` | “Removable fees” callout |
| `target_counter_otd` | Counter OTD hero number |
| `projected_customer_savings` | Savings vs dealer `quoted_otd` (numeric) |
| `dealer_acceptance_probability` | Gauge / tooltip |
| `anti_deflection_email` | “Copy email” panel |
| `audited_fees[]` | Line-item table (show `recommended_amount`) |

## Example: structured worksheet (skip parser)

When the demo already has JSON line items (fixture mode):

```bash
curl -s -X POST http://127.0.0.1:8000/audit \
  -H 'Content-Type: application/json' \
  -d @data/fixtures/ca_camry_worksheet.json
```

Body shape matches `AuditRequest`: `{ "worksheet": { ... }, "aggression_discount": 0.03 }`. The full pack lives under [data/fixtures/README.md](../data/fixtures/README.md).

## Deploy options (pick one)

1. **Fly.io / Render / Railway** — `uvicorn app.api:app --host 0.0.0.0 --port $PORT`; set `GEMINI_API_KEY` only on the server.
2. **Streamlit** — `streamlit run web/streamlit_app.py` for a hosted audit portal (no GH Pages dependency).
3. **GH Pages subpath** — static demo stays on Pages; API URL in demo config points to hosted FastAPI (never embed API keys in static assets).

## Local dev pairing

```bash
# Terminal A
uvicorn app.api:app --reload --port 8000

# Terminal B — sanity check the same path the demo will use
curl -s -X POST http://127.0.0.1:8000/parse-and-audit \
  -H 'Content-Type: application/json' \
  -d '{"text_blob":"Toyota Camry MSRP 42000 Sale 40500 Ceramic 1995","state_hint":"CA"}' \
  | python -m json.tool
```

## Portfolio copy alignment

- Site card: “Dealer-Counter AI” → link **this repo** for code/tests and **YourNextCar demo** for UX.
- When API is deployed, add one line on the demo: “Live audit powered by `vehicle-negotiator-engine`.”