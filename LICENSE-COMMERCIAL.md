# Commercial License & Community Grant (`LICENSE-COMMERCIAL.md`)

**Copyright (c) 2026 Serhii Kupriienko (`espr-battery-dpp-validator`). All rights reserved.**

This repository operates under an **Open-Core Dual-Contour Model** combining an open-source core (**`Apache-2.0`**, [`LICENSE`](LICENSE)) with a commercial **Common Paper Software License Agreement (Version 1.0)** Cover Page for enterprise OEM and multi-tenant SaaS deployments.

## 1. Permanently Open-Source Core (`Apache-2.0`)

The following components remain permanently free and open-source under the **Apache License, Version 2.0**:
- Local CLI (`espr-battery-dpp-validator`) for GS1 Digital Link QR resolution, recycled-content threshold checks, carbon footprint class checks, and JSON-LD DPP validation.
- Pure-Python 3.11+ stdlib engine (`espr_battery_dpp_validator.engine`).
- Local MCP stdio server (`espr-battery-dpp-validator-mcp`).

## 2. Commercial Enterprise Tier (`$199.00/mo` per Workspace)

A commercial license (`ESPR_DPP_LICENSE` token with `ESPR_DPP_ENFORCE_LICENSE=1`) is required for:
1. Organizations with **200+ employees** or **`>= $10M USD`** annual gross revenue running production EU Battery Passport / ESPR registry pipelines.
2. Multi-tenant hosted SaaS or compliance gateways embedding `espr-battery-dpp-validator` for third-party manufacturers.

## 3. Community Seed Grant (`$0/mo`, `< 200` Employees)

Organizations with fewer than 200 employees and less than $10M USD annual gross revenue may self-host for internal DPP compliance at no cost (`ESPR_DPP_ENFORCE_LICENSE=0`).
