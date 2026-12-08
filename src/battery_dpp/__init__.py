"""EU ESPR & Battery Regulation (EU 2023/1542) Digital Product Passport Validator."""

from .engine import (
    RECYCLED_THRESHOLDS,
    VALID_BATTERY_CATEGORIES,
    VALID_CARBON_CLASSES,
    check_carbon_footprint,
    check_recycled_content,
    resolve_qr_payload,
    validate_dpp_jsonld,
    validate_gtin,
)
from .license_guard import LicenseStatus, check_license
from .models import (
    CarbonFootprintResult,
    DppIssue,
    DppValidationResult,
    GtinResult,
    QrResolutionResult,
    RecycledContentResult,
)

__all__ = [
    "CarbonFootprintResult",
    "DppIssue",
    "DppValidationResult",
    "GtinResult",
    "LicenseStatus",
    "QrResolutionResult",
    "RECYCLED_THRESHOLDS",
    "RecycledContentResult",
    "VALID_BATTERY_CATEGORIES",
    "VALID_CARBON_CLASSES",
    "check_carbon_footprint",
    "check_license",
    "check_recycled_content",
    "resolve_qr_payload",
    "validate_dpp_jsonld",
    "validate_gtin",
]

__version__ = "0.1.1"
