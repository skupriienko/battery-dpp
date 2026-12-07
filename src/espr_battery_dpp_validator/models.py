"""Data models for EU ESPR & Battery Regulation Digital Product Passport validation."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class DppIssue:
    """Single ESPR / Battery Regulation compliance error."""

    code: str
    message: str
    field: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class GtinResult:
    """Result of GS1 GTIN Mod-10 check-digit validation."""

    valid: bool
    gtin: str
    gtin14: str
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class QrResolutionResult:
    """Result of resolving a GS1 Digital Link QR URI."""

    valid: bool
    uri: str
    host: str
    gtin14: str
    serial: str
    batch: str
    link_type: str
    issues: tuple[DppIssue, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return {
            "valid": self.valid,
            "uri": self.uri,
            "host": self.host,
            "gtin14": self.gtin14,
            "serial": self.serial,
            "batch": self.batch,
            "link_type": self.link_type,
            "issues": [i.to_dict() for i in self.issues],
        }


@dataclass(frozen=True, slots=True)
class RecycledContentResult:
    """Result of EU 2023/1542 Art. 8 recycled-content threshold check."""

    valid: bool
    phase: str
    cobalt_pct: float
    lithium_pct: float
    nickel_pct: float
    lead_pct: float | None
    issues: tuple[DppIssue, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return {
            "valid": self.valid,
            "phase": self.phase,
            "cobalt_pct": self.cobalt_pct,
            "lithium_pct": self.lithium_pct,
            "nickel_pct": self.nickel_pct,
            "lead_pct": self.lead_pct,
            "issues": [i.to_dict() for i in self.issues],
        }


@dataclass(frozen=True, slots=True)
class CarbonFootprintResult:
    """Result of EU 2023/1542 Art. 7 carbon footprint class check."""

    valid: bool
    category: str
    kg_co2e_per_kwh: float
    performance_class: str
    issues: tuple[DppIssue, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return {
            "valid": self.valid,
            "category": self.category,
            "kg_co2e_per_kwh": self.kg_co2e_per_kwh,
            "performance_class": self.performance_class,
            "issues": [i.to_dict() for i in self.issues],
        }


@dataclass(frozen=True, slots=True)
class DppValidationResult:
    """Result of validating a complete JSON-LD Battery Digital Product Passport."""

    valid: bool
    passport_id: str
    battery_category: str
    phase: str
    passport_digest: str
    issues: tuple[DppIssue, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return {
            "valid": self.valid,
            "passport_id": self.passport_id,
            "battery_category": self.battery_category,
            "phase": self.phase,
            "passport_digest": self.passport_digest,
            "issues": [i.to_dict() for i in self.issues],
        }
