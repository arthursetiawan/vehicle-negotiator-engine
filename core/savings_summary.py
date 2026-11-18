"""Customer-facing plain-language savings copy (synthetic-safe)."""

from __future__ import annotations


def build_savings_summary(
    *,
    vehicle_label: str,
    state: str,
    quoted_otd: float,
    total_junk_fees: float,
    target_counter_otd: float,
    projected_savings: float,
) -> str:
    """
    One paragraph suitable for a demo UI or API consumers.

    Always includes a synthetic/demo disclaimer—never implies a binding quote.
    """
    label = vehicle_label or "this vehicle"
    junk = total_junk_fees
    target = target_counter_otd
    quoted = quoted_otd

    if junk <= 0 and projected_savings <= 0:
        core = (
            f"On this synthetic {label} worksheet ({state}), we did not flag removable "
            f"dealer add-ons. The clamped out-the-door counter is ${target:,.2f} "
            f"against a quoted OTD of ${quoted:,.2f}."
        )
    elif projected_savings > 0:
        core = (
            f"On this synthetic {label} worksheet ({state}), the audit flags "
            f"${junk:,.2f} in negotiable or excessive fees. A fair clamped counter "
            f"is ${target:,.2f} out the door—about ${projected_savings:,.2f} below "
            f"the dealer quote of ${quoted:,.2f}."
        )
    else:
        core = (
            f"On this synthetic {label} worksheet ({state}), the audit flags "
            f"${junk:,.2f} in negotiable fees, but the counter OTD (${target:,.2f}) "
            f"is pinned by the estimated invoice floor rather than the quoted "
            f"${quoted:,.2f}."
        )

    disclaimer = (
        "Illustrative audit on synthetic or pasted demo data—not financial or legal advice."
    )
    return f"{core} {disclaimer}"