"""Fuzz tests for malformed GTINs, URIs, JSON-LD payloads, and MCP frames."""

from __future__ import annotations

import json
import random

from espr_battery_dpp_validator import resolve_qr_payload, validate_dpp_jsonld, validate_gtin
from espr_battery_dpp_validator.mcp_server import MAX_FRAME_BYTES, handle_request


def test_fuzz_malformed_gtins_never_raise() -> None:
    rng = random.Random(42)
    chars = "0123456789ABCDEF- "
    for _ in range(100):
        candidate = "".join(rng.choice(chars) for _ in range(rng.randint(0, 18)))
        res = validate_gtin(candidate)
        assert isinstance(res.valid, bool)


def test_fuzz_malformed_qr_uris() -> None:
    for uri in ("", "not-a-url", "https://", "https://example.com/01/bad/21/"):
        res = resolve_qr_payload(uri)
        assert res.valid is False
        assert len(res.issues) >= 1


def test_fuzz_empty_and_corrupt_dpp_objects() -> None:
    res = validate_dpp_jsonld({})
    assert res.valid is False
    assert len(res.issues) >= 4


def test_fuzz_mcp_oversized_and_invalid_json() -> None:
    oversized = "z" * (MAX_FRAME_BYTES + 1)
    err = handle_request(oversized)
    assert err is not None
    assert err["error"]["code"] == -32000

    bad_json = handle_request("{broken")
    assert bad_json is not None
    assert bad_json["error"]["code"] == -32700

    bad_rpc = handle_request(json.dumps({"jsonrpc": "1.0", "id": 1, "method": "ping"}))
    assert bad_rpc is not None
    assert bad_rpc["error"]["code"] == -32600
