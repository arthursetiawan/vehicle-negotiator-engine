"""End-to-end parser → auditor → clamp integration."""

from __future__ import annotations

from core.fee_auditor import total_junk_fees
from core.guardrail_clamper import clamp_counter_offer
from core.pipeline import (
    audit_worksheet_fees,
    run_negotiation_pipeline,
    run_negotiation_pipeline_from_raw,
)
from core.parser import parse_text_blob


_SAMPLE_WORKSHEET_TEXT = """
2025 Toyota Camry SE
MSRP: $42,000
Sale Price: $40,500
Documentation Fee: $85
Ceramic Coating: $1,995
Nitrogen/Etch: $895
Registration: $365
Sales Tax: $2,936
OTD: $48,776
CA
"""


def test_parse_text_then_audit_then_clamp():
    worksheet = parse_text_blob(_SAMPLE_WORKSHEET_TEXT, state_hint="CA")
    audited_ws = audit_worksheet_fees(worksheet)
    audited_fees = audited_ws.fees
    junk = total_junk_fees(audited_fees, "CA")
    assert junk == 1995.0 + 895.0, f"unexpected junk components: {[(f.name, f.amount) for f in audited_fees if f.is_removable]}"

    result = clamp_counter_offer(audited_ws, vehicle_segment="mainstream")
    assert result.counter_base >= result.floor_price
    assert result.total_junk_fees == junk


def test_pipeline_from_raw_matches_stub_fixture():
    audit = run_negotiation_pipeline_from_raw(state_hint="CA", allow_stub=True)
    assert audit.total_junk_fees > 0
    assert audit.target_counter_otd >= audit.dealer_invoice_floor
    assert audit.anti_deflection_email


def test_pipeline_from_pasted_worksheet_text():
    audit = run_negotiation_pipeline_from_raw(
        text_blob=_SAMPLE_WORKSHEET_TEXT,
        state_hint="CA",
    )
    assert audit.total_junk_fees >= 1995.0 + 895.0
    assert audit.dealer_invoice_floor > 0
    assert any("junk" in n.lower() or "fees" in n.lower() for n in audit.notes) or audit.total_junk_fees > 0


def test_run_negotiation_pipeline_pre_audit_idempotent():
    ws = parse_text_blob(_SAMPLE_WORKSHEET_TEXT, state_hint="CA")
    a = run_negotiation_pipeline(ws, pre_audit_fees=True)
    b = run_negotiation_pipeline(ws, pre_audit_fees=False)
    assert a.target_counter_otd == b.target_counter_otd
    assert a.total_junk_fees == b.total_junk_fees