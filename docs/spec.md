# `battery-dpp` Specification (v0.1.1)

## Overview

Prevent EU Battery Regulation (2023/1542) market-access blocks. Validates Digital Product Passport JSON-LD, GS1 Digital Link QR payloads, carbon footprint classes, and recycled-content thresholds.

## Problem Statement

EV and industrial battery OEMs risk EU customs holds and market-surveillance fines when Digital Product Passport JSON-LD payloads miss mandatory carbon-footprint classes, recycled-content thresholds, or valid GS1 Digital Link URIs. Fixing passport schemas after QR printing is expensive.

## Public Python API (`battery_dpp`)

- `CarbonFootprintResult`
- `DppIssue`
- `DppValidationResult`
- `GtinResult`
- `LicenseStatus`
- `QrResolutionResult`
- `RECYCLED_THRESHOLDS`
- `RecycledContentResult`
- `VALID_BATTERY_CATEGORIES`
- `VALID_CARBON_CLASSES`
- `check_carbon_footprint`
- `check_license`
- `check_recycled_content`
- `resolve_qr_payload`
- `validate_dpp_jsonld`
- `validate_gtin`

## CLI Interface

Primary entrypoint: `battery-dpp`

Subcommands:

- `resolve-qr`
- `check-recycled`
- `check-carbon`
- `validate-dpp`
- `check-license`

Exit codes:
- `0`: Validation passed or informational command succeeded.
- `1`: Validation failed (errors detected) or invalid arguments.

## MCP Server

Run `battery-dpp-mcp` for stdio Model Context Protocol integration.

## Security & Determinism

- Zero `#![forbid(unsafe_code)]` violations across Python and Rust sources.
- Zero hardcoded credentials or secret tokens.
- Offline-first deterministic validation by default.
