"""Unit tests for EU ESPR & Battery Regulation DPP validator."""

from __future__ import annotations

import hashlib
import hmac

import pytest

from espr_battery_dpp_validator import (
    check_carbon_footprint,
    check_license,
    check_recycled_content,
    resolve_qr_payload,
    validate_dpp_jsonld,
    validate_gtin,
)


def test_validate_gtin_mod10() -> None:
    ok = validate_gtin("09506000134352")
    assert ok.valid is True
    assert ok.gtin14 == "09506000134352"

    bad = validate_gtin("09506000134359")
    assert bad.valid is False


def test_resolve_qr_payload_valid_and_batch() -> None:
    res = resolve_qr_payload(
        "https://id.gs1.org/01/09506000134352/10/BATCH99/21/SER-001?linkType=gs1:pip"
    )
    assert res.valid is True
    assert res.gtin14 == "09506000134352"
    assert res.batch == "BATCH99"
    assert res.serial == "SER-001"
    assert res.link_type == "gs1:pip"


def test_recycled_content_2031_and_2036_phases() -> None:
    ok_2031 = check_recycled_content("2031", cobalt_pct=16.0, lithium_pct=6.0, nickel_pct=6.0)
    assert ok_2031.valid is True

    fail_2036 = check_recycled_content("2036", cobalt_pct=16.0, lithium_pct=6.0, nickel_pct=6.0)
    assert fail_2036.valid is False
    assert len(fail_2036.issues) == 3


def test_carbon_footprint_valid_and_invalid() -> None:
    assert check_carbon_footprint("EV", 58.4, "B").valid is True
    bad = check_carbon_footprint("EV", -1.0, "Z")
    assert bad.valid is False
    codes = {i.code for i in bad.issues}
    assert "INVALID_CARBON_VALUE" in codes
    assert "INVALID_CARBON_CLASS" in codes


def test_validate_dpp_jsonld_full_passport() -> None:
    passport = {
        "@context": ["https://www.w3.org/ns/credentials/v2"],
        "@type": ["BatteryPassport", "DigitalProductPassport"],
        "id": "https://id.gs1.org/01/09506000134352/21/BAT-2026-001",
        "batteryCategory": "EV",
        "manufacturer": {"name": "EuroCell GmbH"},
        "carbonFootprint": {"kgCo2ePerKwh": 61.2, "performanceClass": "B"},
        "recycledContent": {"cobaltPct": 18.0, "lithiumPct": 8.0, "nickelPct": 10.0},
    }
    res = validate_dpp_jsonld(passport, phase="2031")
    assert res.valid is True
    assert len(res.passport_digest) == 64


def test_license_guard_modes(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ESPR_DPP_ENFORCE_LICENSE", raising=False)
    assert check_license().authorized is True

    monkeypatch.setenv("ESPR_DPP_ENFORCE_LICENSE", "1")
    monkeypatch.delenv("ESPR_DPP_LICENSE", raising=False)
    assert check_license().authorized is False

    secret = "espr-secret"
    payload = "espr_dpp_live_oem1"
    sig = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    monkeypatch.setenv("ESPR_DPP_SIGNING_SECRET", secret)
    assert check_license(f"{payload}.{sig}").authorized is True
    assert check_license(f"{payload}.wrong").authorized is False
