"""Unit tests for customer-facing savings copy."""

from __future__ import annotations

from core.savings_summary import build_savings_summary


def test_savings_summary_positive_savings():
    text = build_savings_summary(
        vehicle_label="2025 Toyota Camry",
        state="CA",
        quoted_otd=45_000.0,
        total_junk_fees=2_890.0,
        target_counter_otd=41_500.0,
        projected_savings=3_500.0,
    )
    assert "2,890" in text
    assert "3,500" in text
    assert "synthetic" in text.lower()
    assert "not financial" in text.lower()


def test_savings_summary_disclaimer_always_present():
    text = build_savings_summary(
        vehicle_label="",
        state="TX",
        quoted_otd=30_000.0,
        total_junk_fees=0.0,
        target_counter_otd=29_500.0,
        projected_savings=0.0,
    )
    assert "Illustrative audit" in text