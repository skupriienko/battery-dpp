"""Property-based invariant tests for GS1 GTIN, recycled thresholds, and digests."""

from __future__ import annotations

from espr_battery_dpp_validator import (
    RECYCLED_THRESHOLDS,
    check_recycled_content,
    validate_dpp_jsonld,
    validate_gtin,
)


def _make_gtin14(body13: str) -> str:
    total = sum(int(ch) * (3 if idx % 2 == 0 else 1) for idx, ch in enumerate(body13))
    check = (10 - (total % 10)) % 10
    return f"{body13}{check}"


def test_property_gtin_check_digit_uniqueness() -> None:
    for prefix in ("0950600013435", "0123456789012", "4006381333931"):
        gtin = _make_gtin14(prefix)
        assert validate_gtin(gtin).valid is True
        bad_check = (int(gtin[-1]) + 1) % 10
        assert validate_gtin(f"{prefix}{bad_check}").valid is False


def test_property_phase_thresholds_monotonic_2031_to_2036() -> None:
    t31 = RECYCLED_THRESHOLDS["2031"]
    t36 = RECYCLED_THRESHOLDS["2036"]
    for metal in ("cobalt", "lithium", "nickel", "lead"):
        assert t36[metal] >= t31[metal]


def test_property_recycled_boundary_exact_min_passes() -> None:
    for phase, mins in RECYCLED_THRESHOLDS.items():
        res = check_recycled_content(
            phase=phase,
            cobalt_pct=mins["cobalt"],
            lithium_pct=mins["lithium"],
            nickel_pct=mins["nickel"],
            lead_pct=mins["lead"],
        )
        assert res.valid is True


def test_property_dpp_digest_key_order_invariant() -> None:
    p1 = {
        "@context": ["https://www.w3.org/ns/credentials/v2"],
        "@type": "BatteryPassport",
        "id": "urn:uuid:11111111-1111-1111-1111-111111111111",
        "batteryCategory": "PORTABLE",
        "manufacturer": {"name": "CellCo"},
        "recycledContent": {"cobaltPct": 16.0, "lithiumPct": 6.0, "nickelPct": 6.0},
    }
    p2 = dict(reversed(list(p1.items())))
    assert validate_dpp_jsonld(p1).passport_digest == validate_dpp_jsonld(p2).passport_digest
