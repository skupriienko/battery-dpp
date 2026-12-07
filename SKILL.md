---
name: espr-battery-dpp-validator
description: Validate EU ESPR & Battery Regulation (EU 2023/1542) JSON-LD Digital Product Passports, GS1 Digital Link URIs, Carbon Footprint Classes, and Recycled-Content Thresholds.
---

# espr-battery-dpp-validator

Zero-dependency Python 3.11+ validator for EU Battery Regulation (EU 2023/1542) & ESPR Digital Product Passports.

## CLI Commands

- `espr-battery-dpp-validator resolve-qr --uri <GS1_DIGITAL_LINK_URI>`
- `espr-battery-dpp-validator check-recycled --phase <declaration-only|2031|2036> --cobalt <PCT> --lithium <PCT> --nickel <PCT> [--lead <PCT>]`
- `espr-battery-dpp-validator check-carbon --category <EV|LMT|INDUSTRIAL|SLI|PORTABLE> --kg-co2e-kwh <FLOAT> --perf-class <A|B|C|D|E>`
- `espr-battery-dpp-validator validate-dpp --dpp-json <PATH> [--phase <declaration-only|2031|2036>]`
- `espr-battery-dpp-validator check-license [--token <TOKEN>]`

## MCP Server (`espr-battery-dpp-validator-mcp`)

Protocol: MCP `2026-07-28` stdio JSON-RPC 2.0 (4 MiB frame guard).
Tools: `resolve_qr_payload`, `validate_gtin`, `check_recycled_content`, `check_carbon_footprint`, `validate_dpp_jsonld`.
