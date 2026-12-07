"""Mutation-killing tests for ESPR & Battery Regulation DPP rules."""

from __future__ import annotations

from espr_battery_dpp_validator import (
    check_recycled_content,
    resolve_qr_payload,
    validate_dpp_jsonld,
)


def test_mutation_http_uri_rejected_as_insecure() -> None:
    res = resolve_qr_payload("http://id.gs1.org/01/09506000134352/21/SER-1")
    assert res.valid is False
    assert any(i.code == "INSECURE_SCHEME" for i in res.issues)


def test_mutation_missing_serial_rejected() -> None:
    res = resolve_qr_payload("https://id.gs1.org/01/09506000134352")
    assert res.valid is False
    assert any(i.code == "MISSING_SERIAL_AI" for i in res.issues)


def test_mutation_lead_threshold_checked_when_provided() -> None:
    res = check_recycled_content(
        "2031", cobalt_pct=20.0, lithium_pct=10.0, nickel_pct=10.0, lead_pct=84.9
    )
    assert res.valid is False
    assert any(i.field == "lead_pct" for i in res.issues)


def test_mutation_ev_requires_carbon_footprint() -> None:
    passport = {
        "@context": ["https://www.w3.org/ns/credentials/v2"],
        "@type": "BatteryPassport",
        "id": "urn:uuid:22222222-2222-2222-2222-222222222222",
        "batteryCategory": "EV",
        "manufacturer": {"name": "EuroCell GmbH"},
        "recycledContent": {"cobaltPct": 20.0, "lithiumPct": 10.0, "nickelPct": 10.0},
    }
    res = validate_dpp_jsonld(passport, phase="2031")
    assert res.valid is False
    assert any(i.code == "MISSING_CARBON_FOOTPRINT" for i in res.issues)
