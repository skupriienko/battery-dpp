"""MCP 2026-07-28 stdio JSON-RPC 2.0 server for espr-battery-dpp-validator."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from . import __version__
from .engine import (
    check_carbon_footprint,
    check_recycled_content,
    resolve_qr_payload,
    validate_dpp_jsonld,
    validate_gtin,
)

MCP_PROTOCOL_VERSION = "2026-07-28"
MAX_FRAME_BYTES = 4 * 1024 * 1024  # 4 MiB guard

TOOLS: list[dict[str, Any]] = [
    {
        "name": "validate_gtin",
        "description": "Validate GS1 GTIN-8/12/13/14 Mod-10 check digit.",
        "inputSchema": {
            "type": "object",
            "properties": {"gtin": {"type": "string"}},
            "required": ["gtin"],
        },
    },
    {
        "name": "resolve_qr_payload",
        "description": "Parse and validate a GS1 Digital Link QR URI for a Battery Passport.",
        "inputSchema": {
            "type": "object",
            "properties": {"uri": {"type": "string"}},
            "required": ["uri"],
        },
    },
    {
        "name": "check_recycled_content",
        "description": "Check Cobalt, Lithium, Nickel, and Lead recycled-content thresholds.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "phase": {"type": "string"},
                "cobalt_pct": {"type": "number"},
                "lithium_pct": {"type": "number"},
                "nickel_pct": {"type": "number"},
                "lead_pct": {"type": "number"},
            },
            "required": ["phase", "cobalt_pct", "lithium_pct", "nickel_pct"],
        },
    },
    {
        "name": "check_carbon_footprint",
        "description": "Validate Battery carbon footprint intensity and performance class A-E.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "category": {"type": "string"},
                "kg_co2e_per_kwh": {"type": "number"},
                "performance_class": {"type": "string"},
            },
            "required": ["category", "kg_co2e_per_kwh", "performance_class"],
        },
    },
    {
        "name": "validate_dpp_jsonld",
        "description": "Validate an EU Battery Regulation / ESPR JSON-LD Digital Product Passport.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "passport": {"type": "object"},
                "phase": {"type": "string"},
            },
            "required": ["passport"],
        },
    },
]


def _jsonrpc_error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _jsonrpc_result(req_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "validate_gtin":
        return validate_gtin(str(args["gtin"])).to_dict()

    if name == "resolve_qr_payload":
        return resolve_qr_payload(str(args["uri"])).to_dict()

    if name == "check_recycled_content":
        lead = float(args["lead_pct"]) if args.get("lead_pct") is not None else None
        return check_recycled_content(
            phase=str(args["phase"]),
            cobalt_pct=float(args["cobalt_pct"]),
            lithium_pct=float(args["lithium_pct"]),
            nickel_pct=float(args["nickel_pct"]),
            lead_pct=lead,
        ).to_dict()

    if name == "check_carbon_footprint":
        return check_carbon_footprint(
            category=str(args["category"]),
            kg_co2e_per_kwh=float(args["kg_co2e_per_kwh"]),
            performance_class=str(args["performance_class"]),
        ).to_dict()

    if name == "validate_dpp_jsonld":
        passport = args.get("passport")
        if not isinstance(passport, dict):
            raise ValueError("'passport' must be an object")
        return validate_dpp_jsonld(
            passport=passport,
            phase=str(args.get("phase", "2031")),
        ).to_dict()

    raise KeyError(f"Unknown tool: {name}")


def handle_request(raw_line: str) -> dict[str, Any] | None:
    """Process a single JSON-RPC 2.0 request line."""
    if len(raw_line.encode("utf-8")) > MAX_FRAME_BYTES:
        return _jsonrpc_error(None, -32000, "Frame exceeds 4 MiB limit")

    try:
        msg = json.loads(raw_line)
    except json.JSONDecodeError as exc:
        return _jsonrpc_error(None, -32700, f"Parse error: {exc}")

    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
        return _jsonrpc_error(None, -32600, "Invalid JSON-RPC 2.0 request")

    req_id = msg.get("id")
    method = msg.get("method")
    params = msg.get("params") or {}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return _jsonrpc_result(
            req_id,
            {
                "protocolVersion": MCP_PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {
                    "name": "espr-battery-dpp-validator-mcp",
                    "version": __version__,
                },
            },
        )

    if method == "ping":
        return _jsonrpc_result(req_id, {})

    if method == "tools/list":
        return _jsonrpc_result(req_id, {"tools": TOOLS})

    if method == "tools/call":
        if not isinstance(params, dict) or "name" not in params:
            return _jsonrpc_error(req_id, -32602, "Missing tool name")
        tool_name = str(params["name"])
        arguments = params.get("arguments") or {}
        if not isinstance(arguments, dict):
            return _jsonrpc_error(req_id, -32602, "Tool arguments must be an object")
        try:
            payload = _call_tool(tool_name, arguments)
        except KeyError as exc:
            return _jsonrpc_error(req_id, -32601, str(exc))
        except (ValueError, TypeError) as exc:
            return _jsonrpc_error(req_id, -32602, f"Invalid arguments: {exc}")
        return _jsonrpc_result(
            req_id,
            {
                "content": [{"type": "text", "text": json.dumps(payload)}],
                "structuredContent": payload,
                "isError": False,
            },
        )

    if req_id is None:
        return None
    return _jsonrpc_error(req_id, -32601, f"Method not found: {method}")


def serve_stdio(stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout) -> int:
    """Run MCP 2026-07-28 stdio loop until EOF."""
    while True:
        line = stdin.readline(MAX_FRAME_BYTES + 2)
        if not line:
            break
        stripped = line.rstrip("\r\n")
        if not stripped:
            continue
        response = handle_request(stripped)
        if response is not None:
            stdout.write(json.dumps(response) + "\n")
            stdout.flush()
    return 0


def main() -> int:
    """Entrypoint for espr-battery-dpp-validator-mcp."""
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
