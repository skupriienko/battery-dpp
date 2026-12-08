---
name: battery-dpp
description: Validate EU ESPR & Battery Regulation (EU 2023/1542) JSON-LD Digital Product Passports, GS1 Digital Link URIs, Carbon Footprint Classes, and Recycled-Content Thresholds.
---

# battery-dpp

Zero-dependency Python 3.11+ validator for EU Battery Regulation (EU 2023/1542) & ESPR Digital Product Passports.

## CLI Commands

- `battery-dpp resolve-qr --uri <GS1_DIGITAL_LINK_URI>`
- `battery-dpp check-recycled --phase <declaration-only|2031|2036> --cobalt <PCT> --lithium <PCT> --nickel <PCT> [--lead <PCT>]`
- `battery-dpp check-carbon --category <EV|LMT|INDUSTRIAL|SLI|PORTABLE> --kg-co2e-kwh <FLOAT> --perf-class <A|B|C|D|E>`
- `battery-dpp validate-dpp --dpp-json <PATH> [--phase <declaration-only|2031|2036>]`
- `battery-dpp check-license [--token <TOKEN>]`

## MCP Server (`battery-dpp-mcp`)

Protocol: MCP `2026-07-28` stdio JSON-RPC 2.0 (4 MiB frame guard).
Tools: `resolve_qr_payload`, `validate_gtin`, `check_recycled_content`, `check_carbon_footprint`, `validate_dpp_jsonld`.
