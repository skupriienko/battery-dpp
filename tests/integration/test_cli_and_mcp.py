"""Integration tests for CLI subcommands and MCP 2026-07-28 stdio server."""

from __future__ import annotations

import io
import json
from pathlib import Path

from espr_battery_dpp_validator.cli import main as cli_main
from espr_battery_dpp_validator.mcp_server import MCP_PROTOCOL_VERSION, serve_stdio


def test_integration_cli_end_to_end(tmp_path: Path) -> None:
    assert (
        cli_main(
            ["resolve-qr", "--uri", "https://id.gs1.org/01/09506000134352/21/BAT-1"]
        )
        == 0
    )
    assert cli_main(["resolve-qr", "--uri", "http://id.gs1.org/01/09506000134352/21/BAT-1"]) == 1
    assert (
        cli_main(
            [
                "check-recycled",
                "--phase",
                "2031",
                "--cobalt",
                "16.0",
                "--lithium",
                "6.0",
                "--nickel",
                "6.0",
            ]
        )
        == 0
    )
    assert (
        cli_main(
            [
                "check-carbon",
                "--category",
                "EV",
                "--kg-co2e-kwh",
                "55.0",
                "--perf-class",
                "A",
            ]
        )
        == 0
    )

    dpp_path = tmp_path / "dpp.json"
    dpp_path.write_text(
        json.dumps(
            {
                "@context": ["https://www.w3.org/ns/credentials/v2"],
                "@type": "BatteryPassport",
                "id": "https://id.gs1.org/01/09506000134352/21/BAT-1",
                "batteryCategory": "EV",
                "manufacturer": {"name": "EuroCell GmbH"},
                "carbonFootprint": {"kgCo2ePerKwh": 55.0, "performanceClass": "A"},
                "recycledContent": {"cobaltPct": 16.0, "lithiumPct": 6.0, "nickelPct": 6.0},
            }
        ),
        encoding="utf-8",
    )
    assert cli_main(["validate-dpp", "--dpp-json", str(dpp_path), "--phase", "2031"]) == 0
    assert cli_main(["check-license"]) == 0


def test_integration_mcp_stdio_session() -> None:
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "ping"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "resolve_qr_payload",
                "arguments": {"uri": "https://id.gs1.org/01/09506000134352/21/BAT-1"},
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {
                "name": "check_recycled_content",
                "arguments": {
                    "phase": "2036",
                    "cobalt_pct": 16.0,
                    "lithium_pct": 6.0,
                    "nickel_pct": 6.0,
                },
            },
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n")
    stdout = io.StringIO()
    assert serve_stdio(stdin=stdin, stdout=stdout) == 0

    lines = [json.loads(line) for line in stdout.getvalue().splitlines() if line.strip()]
    assert len(lines) == 5
    assert lines[0]["result"]["protocolVersion"] == MCP_PROTOCOL_VERSION
    assert lines[1]["result"] == {}
    assert len(lines[2]["result"]["tools"]) >= 4
    assert lines[3]["result"]["structuredContent"]["valid"] is True
    assert lines[4]["result"]["structuredContent"]["valid"] is False
