# `battery-dpp`

![Version](https://img.shields.io/badge/version-0.1.1-blue)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/downloads/)

**EU ESPR Battery Digital Product Passport Gate** — Prevent EU Battery Regulation (2023/1542) market-access blocks. Validates Digital Product Passport JSON-LD, GS1 Digital Link QR payloads, carbon footprint classes, and recycled-content thresholds.

## Why This Exists

EV and industrial battery OEMs risk EU customs holds and market-surveillance fines when Digital Product Passport JSON-LD payloads miss mandatory carbon-footprint classes, recycled-content thresholds, or valid GS1 Digital Link URIs. Fixing passport schemas after QR printing is expensive.

## Quickstart & Verified Examples

Install editable or from source in Python 3.11+:

```bash
pip install -e .
battery-dpp check-license --json
python examples/quickstart.py
```

Key capabilities:

- **Zero Runtime Python Dependencies:** Runs on Python `>=3.11` standard library.
- **Deterministic Validation:** Repeatable pass/fail outputs suited for CI/CD gates and pre-flight audits.
- **MCP Server (`battery-dpp-mcp`):** Exposes deterministic validation tools over stdio MCP.

## Technical Architecture & Specialist Reference

See [docs/spec.md](docs/spec.md) for the full technical specification, schema rules, and exit codes.

- `src/battery_dpp/__init__.py`: Public Python API (16 exported symbols).
- `src/battery_dpp/cli.py`: CLI entrypoint supporting `resolve-qr, check-recycled, check-carbon, validate-dpp, check-license` subcommands.
- `src/battery_dpp/mcp_server.py`: Stdio MCP server entrypoint (`battery-dpp-mcp`).
- `examples/quickstart.py`: Runnable end-to-end verification script.
- `tests/`: Unit, integration, property, and mutation/fuzz test suites.

## When NOT to Use

- **Not an EU DPP Registry Server:** Validates passport payloads and QR links locally; it does not host or register records with EU authorities.
- **Not an LCA Carbon Calculator:** Verifies declared carbon footprint values and performance classes rather than computing lifecycle emissions.
- **Not a Hardware QR Printer:** Generates and checks GS1 Digital Link strings without driving label hardware.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/