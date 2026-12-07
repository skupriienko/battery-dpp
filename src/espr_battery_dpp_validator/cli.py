"""CLI entrypoint for espr-battery-dpp-validator."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .engine import (
    check_carbon_footprint,
    check_recycled_content,
    resolve_qr_payload,
    validate_dpp_jsonld,
)
from .license_guard import check_license


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="espr-battery-dpp-validator",
        description="EU ESPR & Battery Regulation Digital Product Passport Validator",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_qr = sub.add_parser("resolve-qr", help="Resolve and validate a GS1 Digital Link QR URI")
    p_qr.add_argument("--uri", required=True)

    p_rec = sub.add_parser("check-recycled", help="Check EU 2023/1542 Art. 8 recycled content")
    p_rec.add_argument("--phase", default="2031", choices=["declaration-only", "2031", "2036"])
    p_rec.add_argument("--cobalt", required=True, type=float)
    p_rec.add_argument("--lithium", required=True, type=float)
    p_rec.add_argument("--nickel", required=True, type=float)
    p_rec.add_argument("--lead", type=float, default=None)

    p_cf = sub.add_parser("check-carbon", help="Check EU 2023/1542 Art. 7 carbon footprint class")
    p_cf.add_argument("--category", required=True)
    p_cf.add_argument("--kg-co2e-kwh", required=True, type=float)
    p_cf.add_argument("--perf-class", required=True)

    p_dpp = sub.add_parser("validate-dpp", help="Validate a JSON-LD Battery Passport file")
    p_dpp.add_argument("--dpp-json", required=True, type=Path)
    p_dpp.add_argument("--phase", default="2031", choices=["declaration-only", "2031", "2036"])

    p_lic = sub.add_parser("check-license", help="Check commercial license status")
    p_lic.add_argument("--token", default=None)

    return parser


def main(argv: list[str] | None = None) -> int:
    """Run CLI and return POSIX exit code."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "resolve-qr":
        res = resolve_qr_payload(args.uri)
        print(json.dumps(res.to_dict(), indent=2))
        return 0 if res.valid else 1

    if args.command == "check-recycled":
        rc_res = check_recycled_content(
            phase=args.phase,
            cobalt_pct=args.cobalt,
            lithium_pct=args.lithium,
            nickel_pct=args.nickel,
            lead_pct=args.lead,
        )
        print(json.dumps(rc_res.to_dict(), indent=2))
        return 0 if rc_res.valid else 1

    if args.command == "check-carbon":
        cf_res = check_carbon_footprint(
            category=args.category,
            kg_co2e_per_kwh=args.kg_co2e_kwh,
            performance_class=args.perf_class,
        )
        print(json.dumps(cf_res.to_dict(), indent=2))
        return 0 if cf_res.valid else 1

    if args.command == "validate-dpp":
        raw = json.loads(args.dpp_json.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            print(json.dumps({"error": "DPP JSON must be an object"}), file=sys.stderr)
            return 1
        dpp_res = validate_dpp_jsonld(raw, phase=args.phase)
        print(json.dumps(dpp_res.to_dict(), indent=2))
        return 0 if dpp_res.valid else 1

    if args.command == "check-license":
        status = check_license(token=args.token)
        print(json.dumps(status.to_dict(), indent=2))
        return 0 if status.authorized else 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
