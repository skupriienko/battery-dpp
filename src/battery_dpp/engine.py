"""Core EU ESPR & Battery Regulation (EU 2023/1542) DPP validation engine."""

from __future__ import annotations

import hashlib
import json
import math
from typing import Any
from urllib.parse import parse_qs, urlparse

from .models import (
    CarbonFootprintResult,
    DppIssue,
    DppValidationResult,
    GtinResult,
    QrResolutionResult,
    RecycledContentResult,
)

VALID_BATTERY_CATEGORIES: frozenset[str] = frozenset(
    {"EV", "LMT", "INDUSTRIAL", "SLI", "PORTABLE"}
)
VALID_CARBON_CLASSES: frozenset[str] = frozenset({"A", "B", "C", "D", "E"})
_CARBON_REQUIRED_CATEGORIES: frozenset[str] = frozenset({"EV", "LMT", "INDUSTRIAL"})

# EU 2023/1542 Article 8 minimum recycled content thresholds (%)
RECYCLED_THRESHOLDS: dict[str, dict[str, float]] = {
    "declaration-only": {"cobalt": 0.0, "lithium": 0.0, "nickel": 0.0, "lead": 0.0},
    "2031": {"cobalt": 16.0, "lithium": 6.0, "nickel": 6.0, "lead": 85.0},
    "2036": {"cobalt": 26.0, "lithium": 12.0, "nickel": 15.0, "lead": 85.0},
}


def validate_gtin(raw: str) -> GtinResult:
    """Validate GS1 GTIN-8, GTIN-12, GTIN-13, or GTIN-14 Mod-10 check digit."""
    digits = raw.strip()
    if not digits.isdigit() or len(digits) not in (8, 12, 13, 14):
        return GtinResult(
            valid=False,
            gtin=digits,
            gtin14="",
            reason="GTIN must be 8, 12, 13, or 14 ASCII digits",
        )

    gtin14 = digits.zfill(14)
    body = gtin14[:-1]
    check_digit = int(gtin14[-1])
    total = 0
    for idx, ch in enumerate(body):
        weight = 3 if idx % 2 == 0 else 1
        total += int(ch) * weight
    expected = (10 - (total % 10)) % 10
    if check_digit != expected:
        return GtinResult(
            valid=False,
            gtin=digits,
            gtin14=gtin14,
            reason=f"Invalid GS1 check digit; expected {expected}, got {check_digit}",
        )
    return GtinResult(
        valid=True,
        gtin=digits,
        gtin14=gtin14,
        reason="Valid GS1 GTIN",
    )


def resolve_qr_payload(uri: str) -> QrResolutionResult:
    """Parse and validate a GS1 Digital Link QR URI for a Battery Passport."""
    cleaned = uri.strip()
    issues: list[DppIssue] = []
    parsed = urlparse(cleaned)

    if parsed.scheme.lower() != "https":
        issues.append(
            DppIssue(
                code="INSECURE_SCHEME",
                message="GS1 Digital Link URI must use https://",
                field="uri",
            )
        )
    if not parsed.netloc:
        issues.append(
            DppIssue(code="MISSING_HOST", message="GS1 Digital Link URI missing host", field="uri")
        )

    segments = [seg for seg in parsed.path.split("/") if seg]
    ai_map: dict[str, str] = {}
    idx = 0
    while idx + 1 < len(segments):
        ai_code = segments[idx]
        ai_val = segments[idx + 1]
        if ai_code in ("01", "10", "21"):
            ai_map[ai_code] = ai_val
            idx += 2
        else:
            idx += 1

    gtin_raw = ai_map.get("01", "")
    serial = ai_map.get("21", "")
    batch = ai_map.get("10", "")

    if not gtin_raw:
        issues.append(
            DppIssue(code="MISSING_GTIN_AI", message="Missing /01/<GTIN> path segment", field="uri")
        )
        gtin14 = ""
    else:
        gtin_res = validate_gtin(gtin_raw)
        gtin14 = gtin_res.gtin14
        if not gtin_res.valid:
            issues.append(DppIssue(code="INVALID_GTIN", message=gtin_res.reason, field="01"))

    if not serial:
        issues.append(
            DppIssue(
                code="MISSING_SERIAL_AI",
                message="Battery Passport requires /21/<serial> path segment",
                field="21",
            )
        )

    query = parse_qs(parsed.query)
    link_type = query.get("linkType", [""])[0]

    return QrResolutionResult(
        valid=len(issues) == 0,
        uri=cleaned,
        host=parsed.netloc.lower(),
        gtin14=gtin14,
        serial=serial,
        batch=batch,
        link_type=link_type,
        issues=tuple(issues),
    )


def check_recycled_content(
    phase: str,
    cobalt_pct: float,
    lithium_pct: float,
    nickel_pct: float,
    lead_pct: float | None = None,
) -> RecycledContentResult:
    """Verify declared recycled-content percentages against EU 2023/1542 Art. 8 phase."""
    norm_phase = phase.strip().lower()
    issues: list[DppIssue] = []

    thresholds = RECYCLED_THRESHOLDS.get(norm_phase)
    if thresholds is None:
        issues.append(
            DppIssue(
                code="UNKNOWN_PHASE",
                message=f"Unsupported phase {phase!r}; expected declaration-only, 2031, or 2036",
                field="phase",
            )
        )
        return RecycledContentResult(
            valid=False,
            phase=norm_phase,
            cobalt_pct=cobalt_pct,
            lithium_pct=lithium_pct,
            nickel_pct=nickel_pct,
            lead_pct=lead_pct,
            issues=tuple(issues),
        )

    checks: list[tuple[str, float, float]] = [
        ("cobalt", cobalt_pct, thresholds["cobalt"]),
        ("lithium", lithium_pct, thresholds["lithium"]),
        ("nickel", nickel_pct, thresholds["nickel"]),
    ]
    if lead_pct is not None:
        checks.append(("lead", lead_pct, thresholds["lead"]))

    for name, val, minimum in checks:
        if not math.isfinite(val) or val < 0.0 or val > 100.0:
            issues.append(
                DppIssue(
                    code="INVALID_PERCENTAGE",
                    message=f"{name} percentage must be between 0 and 100, got {val}",
                    field=f"{name}_pct",
                )
            )
        elif val < minimum:
            issues.append(
                DppIssue(
                    code="RECYCLED_THRESHOLD_NOT_MET",
                    message=(
                        f"{name} recycled content {val:.2f}% is below {norm_phase} "
                        f"minimum of {minimum:.2f}%"
                    ),
                    field=f"{name}_pct",
                )
            )

    return RecycledContentResult(
        valid=len(issues) == 0,
        phase=norm_phase,
        cobalt_pct=cobalt_pct,
        lithium_pct=lithium_pct,
        nickel_pct=nickel_pct,
        lead_pct=lead_pct,
        issues=tuple(issues),
    )


def check_carbon_footprint(
    category: str,
    kg_co2e_per_kwh: float,
    performance_class: str,
) -> CarbonFootprintResult:
    """Validate EU 2023/1542 Art. 7 carbon footprint intensity and performance class."""
    norm_cat = category.strip().upper()
    norm_cls = performance_class.strip().upper()
    issues: list[DppIssue] = []

    if norm_cat not in VALID_BATTERY_CATEGORIES:
        issues.append(
            DppIssue(
                code="INVALID_CATEGORY",
                message=f"Unsupported batteryCategory {category!r}",
                field="category",
            )
        )

    if not math.isfinite(kg_co2e_per_kwh) or kg_co2e_per_kwh <= 0.0:
        issues.append(
            DppIssue(
                code="INVALID_CARBON_VALUE",
                message=f"kgCo2ePerKwh must be > 0, got {kg_co2e_per_kwh}",
                field="kg_co2e_per_kwh",
            )
        )

    if norm_cls not in VALID_CARBON_CLASSES:
        issues.append(
            DppIssue(
                code="INVALID_CARBON_CLASS",
                message=f"performanceClass must be A..E, got {performance_class!r}",
                field="performance_class",
            )
        )

    return CarbonFootprintResult(
        valid=len(issues) == 0,
        category=norm_cat,
        kg_co2e_per_kwh=kg_co2e_per_kwh,
        performance_class=norm_cls,
        issues=tuple(issues),
    )


def validate_dpp_jsonld(
    passport: dict[str, Any],
    phase: str = "2031",
) -> DppValidationResult:
    """Validate an EU Battery Regulation / ESPR JSON-LD Digital Product Passport."""
    issues: list[DppIssue] = []
    passport_id = str(passport.get("id", "")).strip()
    category = str(passport.get("batteryCategory", "")).strip().upper()

    ctx = passport.get("@context")
    if not ctx or (isinstance(ctx, list) and len(ctx) == 0):
        issues.append(
            DppIssue(code="MISSING_JSONLD_CONTEXT", message="Missing @context", field="@context")
        )

    ptype = passport.get("@type")
    if not ptype:
        issues.append(DppIssue(code="MISSING_JSONLD_TYPE", message="Missing @type", field="@type"))

    if not passport_id:
        issues.append(DppIssue(code="MISSING_ID", message="Missing passport id", field="id"))
    elif passport_id.startswith("http"):
        qr_res = resolve_qr_payload(passport_id)
        if not qr_res.valid:
            issues.extend(qr_res.issues)
    elif not passport_id.startswith("urn:"):
        issues.append(
            DppIssue(
                code="INVALID_ID_FORMAT",
                message="Passport id must be a GS1 Digital Link https:// URI or urn:",
                field="id",
            )
        )

    if category not in VALID_BATTERY_CATEGORIES:
        issues.append(
            DppIssue(
                code="INVALID_CATEGORY",
                message=f"Unsupported batteryCategory {category!r}",
                field="batteryCategory",
            )
        )

    manufacturer = passport.get("manufacturer")
    if not isinstance(manufacturer, dict) or not str(manufacturer.get("name", "")).strip():
        issues.append(
            DppIssue(
                code="MISSING_MANUFACTURER",
                message="manufacturer.name is required",
                field="manufacturer",
            )
        )

    carbon = passport.get("carbonFootprint")
    if category in _CARBON_REQUIRED_CATEGORIES:
        if not isinstance(carbon, dict):
            issues.append(
                DppIssue(
                    code="MISSING_CARBON_FOOTPRINT",
                    message=f"carbonFootprint is mandatory for {category} batteries",
                    field="carbonFootprint",
                )
            )
        else:
            try:
                kg_val = float(carbon.get("kgCo2ePerKwh", 0.0))
            except (TypeError, ValueError):
                kg_val = -1.0
            perf_cls = str(carbon.get("performanceClass", ""))
            cf_res = check_carbon_footprint(category, kg_val, perf_cls)
            issues.extend(cf_res.issues)

    recycled = passport.get("recycledContent")
    if not isinstance(recycled, dict):
        issues.append(
            DppIssue(
                code="MISSING_RECYCLED_CONTENT",
                message="recycledContent object is required",
                field="recycledContent",
            )
        )
    else:
        try:
            co = float(recycled.get("cobaltPct", -1.0))
            li = float(recycled.get("lithiumPct", -1.0))
            ni = float(recycled.get("nickelPct", -1.0))
            pb_raw = recycled.get("leadPct")
            pb = float(pb_raw) if pb_raw is not None else None
            rc_res = check_recycled_content(phase, co, li, ni, pb)
            issues.extend(rc_res.issues)
        except (TypeError, ValueError):
            issues.append(
                DppIssue(
                    code="INVALID_RECYCLED_CONTENT",
                    message="recycledContent percentages must be numeric",
                    field="recycledContent",
                )
            )

    canonical = json.dumps(passport, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest().upper()

    return DppValidationResult(
        valid=len(issues) == 0,
        passport_id=passport_id,
        battery_category=category,
        phase=phase.strip().lower(),
        passport_digest=digest,
        issues=tuple(issues),
    )
