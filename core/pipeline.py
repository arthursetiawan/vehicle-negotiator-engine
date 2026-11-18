"""
Canonical business loop: parser → fee auditor → invoice-floor clamp + scripts.

All user-facing entry points (FastAPI, Streamlit, future YourNextCar demo)
should call through here so the three stages stay aligned.
"""

from __future__ import annotations

from typing import Optional

from app.schemas import DealerWorksheet, NegotiationAudit
from core.fee_auditor import audit_fees
from core.guardrail_clamper import run_full_audit
from core.parser import parse_worksheet


def audit_worksheet_fees(worksheet: DealerWorksheet) -> DealerWorksheet:
    """
    Stage 2: classify and clamp line items on a parsed worksheet.

    Returns a copy whose fee rows carry audited categories and recommended amounts.
    """
    audited = audit_fees(worksheet.fees, worksheet.state)
    return worksheet.model_copy(update={"fees": audited})


def run_negotiation_pipeline(
    worksheet: DealerWorksheet,
    *,
    aggression_discount: float = 0.03,
    vehicle_segment: Optional[str] = None,
    pre_audit_fees: bool = False,
) -> NegotiationAudit:
    """
    Stage 2+3 on an already-parsed worksheet: fee audit → clamp → scripts.

    ``pre_audit_fees`` re-applies classification on the worksheet before clamping
    (idempotent when fees were already audited).
    """
    if pre_audit_fees:
        worksheet = audit_worksheet_fees(worksheet)
    return run_full_audit(
        worksheet,
        aggression_discount=aggression_discount,
        vehicle_segment=vehicle_segment,
    )


def run_negotiation_pipeline_from_raw(
    *,
    text_blob: Optional[str] = None,
    image_base64: Optional[str] = None,
    state_hint: Optional[str] = None,
    allow_stub: bool = True,
    aggression_discount: float = 0.03,
    vehicle_segment: Optional[str] = None,
) -> NegotiationAudit:
    """Full loop: parse dirty worksheet → audit fees → clamp counter + emit scripts."""
    worksheet = parse_worksheet(
        image_base64=image_base64,
        text_blob=text_blob,
        state_hint=state_hint,
        allow_stub=allow_stub,
    )
    return run_negotiation_pipeline(
        worksheet,
        aggression_discount=aggression_discount,
        vehicle_segment=vehicle_segment,
    )