"""FastAPI contract smoke tests."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.api import app
from core.parser import mock_worksheet_from_fixture

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_audit_endpoint_with_worksheet():
    ws = mock_worksheet_from_fixture(state="CA")
    response = client.post(
        "/audit",
        json={
            "worksheet": ws.model_dump(),
            "aggression_discount": 0.03,
            "vehicle_segment": "mainstream",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["total_junk_fees"] > 0
    assert body["target_counter_otd"] >= body["dealer_invoice_floor"]
    assert "savings_summary" in body
    assert "synthetic" in body["savings_summary"].lower()
    assert body["projected_customer_savings"] >= 0


def test_parse_and_audit_text_blob():
    text = """
    2025 Honda Accord EX-L
    MSRP $38,000
    Sale Price $36,500
    Ceramic Coating $1,995
    Doc Fee $85
    OTD $41,000
  """
    response = client.post(
        "/parse-and-audit",
        json={"text_blob": text, "state_hint": "CA", "aggression_discount": 0.03},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["dealer_invoice_floor"] > 0
    assert "anti_deflection_email" in body
    assert "savings_summary" in body
    assert "illustrative" in body["savings_summary"].lower()