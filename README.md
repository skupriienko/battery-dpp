# espr-battery-dpp-validator

Deterministic **EU ESPR (EU 2024/1781) & EU Battery Regulation (EU 2023/1542)** Digital Product Passport Validator:
- **GS1 Digital Link URI & QR Resolver**: Parses `https://<host>/01/<GTIN-14>/21/<serial>`, validates HTTPS and GS1 Mod-10 check digits, and extracts GTIN/batch/serial identifiers.
- **Carbon Footprint Performance Class Gate (Art. 7)**: Validates `EV`, `LMT`, and `INDUSTRIAL` (> 2 kWh) carbon footprint intensity (`kg CO2e/kWh`) and performance class (`A`–`E`).
- **Recycled-Content Threshold Gate (Art. 8)**: Enforces EU 2031 (`Co >= 16%`, `Pb >= 85%`, `Li >= 6%`, `Ni >= 6%`) and EU 2036 (`Co >= 26%`, `Pb >= 85%`, `Li >= 12%`, `Ni >= 15%`) recycled-content targets.
- **JSON-LD Battery Passport Gate**: Validates `@context`, `@type`, `batteryCategory`, `manufacturer`, `carbonFootprint`, `recycledContent`, and emits a canonical SHA-256 `passport_digest`.
- **MCP 2026-07-28 Stdio Server**: `espr-battery-dpp-validator-mcp` exposing 5 JSON-RPC 2.0 tools with a 4 MiB frame guard.

## Quick Start

```bash
PYTHONPATH=src python -m espr_battery_dpp_validator.cli resolve-qr \
  --uri "https://id.gs1.org/01/09506000134352/21/BAT-2026-001"

PYTHONPATH=src pytest -W error
```
