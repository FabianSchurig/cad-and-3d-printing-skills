"""Tests for the synchronous SolidCraft MCP client (`sc_mcp.py`)."""

from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

from conftest import load_script

sc = load_script("solidcraft-3d-print/scripts/sc_mcp.py")

FAKE_SERVER = """
import json, sys

allow_paths = [sys.argv[i + 1] for i in range(1, len(sys.argv) - 1) if sys.argv[i] == "--allow-path"]
for raw in sys.stdin:
    req = json.loads(raw)
    rid = req.get("id")
    if rid is None:
        continue
    method = req.get("method")
    if method == "initialize":
        resp = {"jsonrpc": "2.0", "id": rid, "result": {"serverInfo": {"name": "fake"}}}
    elif method == "tools/call":
        name = req["params"]["name"]
        args = req["params"]["arguments"]
        if name == "rpc_fail":
            resp = {"jsonrpc": "2.0", "id": rid, "error": {"code": -32602, "message": "bad args"}}
        elif name == "tool_fail":
            resp = {
                "jsonrpc": "2.0",
                "id": rid,
                "result": {"isError": True, "content": [{"type": "text", "text": "unknown command"}]},
            }
        elif name == "screenshot":
            resp = {
                "jsonrpc": "2.0",
                "id": rid,
                "result": {
                    "isError": False,
                    "content": [{"type": "image", "data": args["b64"]}],
                },
            }
        else:
            payload = {"tool": name, "args": args, "allow_paths": allow_paths}
            resp = {
                "jsonrpc": "2.0",
                "id": rid,
                "result": {"isError": False, "content": [{"type": "text", "text": json.dumps(payload)}]},
            }
    else:
        resp = {"jsonrpc": "2.0", "id": rid, "result": {}}
    sys.stdout.write("non-json log line\\n")
    sys.stdout.write(json.dumps(resp) + "\\n")
    sys.stdout.flush()
"""


def fake_cli(tmp_path: Path) -> list[str]:
    server = tmp_path / "fake_mcp.py"
    server.write_text(FAKE_SERVER, encoding="utf-8")
    return [sys.executable, str(server)]


def test_sequential_calls_and_allow_path(tmp_path: Path):
    results, err = sc.call_mcp(
        [("inspect_design", {}), ("call_command", {"id": "inspect.interference", "params": {}})],
        allow_paths=["C:\\Temp\\exports"],
        cli=fake_cli(tmp_path),
    )
    assert err == ""
    assert not sc.has_errors(results)
    assert len(results) == 2
    first = json.loads(results[0]["result"]["content"][0]["text"])
    second = json.loads(results[1]["result"]["content"][0]["text"])
    assert first["tool"] == "inspect_design"
    assert second["args"]["id"] == "inspect.interference"
    assert first["allow_paths"] == ["C:\\Temp\\exports"]


def test_cli_batch_and_image_extraction(tmp_path: Path):
    png_bytes = b"\x89PNG\r\n\x1a\nfake"
    b64 = base64.b64encode(png_bytes).decode("ascii")
    batch = tmp_path / "calls.json"
    batch.write_text(
        json.dumps([["inspect_design", {}], ["screenshot", {"b64": b64}]]),
        encoding="utf-8",
    )
    img_dir = tmp_path / "shots"
    rc = sc.main(
        [
            "--batch",
            str(batch),
            "--save-images",
            str(img_dir),
            "--prefix",
            "verify",
            "--cli",
            *fake_cli(tmp_path),
        ]
    )
    assert rc == 0
    saved = img_dir / "verify_1_0.png"
    assert saved.read_bytes() == png_bytes


def test_planted_rpc_and_tool_errors_return_exit_1(tmp_path: Path):
    cli = fake_cli(tmp_path)
    assert sc.main(["--call", "rpc_fail", "{}", "--cli", *cli]) == 1
    assert sc.main(["--call", "tool_fail", "{}", "--json", "--cli", *cli]) == 1


def test_planted_usage_and_empty_calls(tmp_path: Path):
    assert sc.main([]) == 3
    assert sc.main(["--call", "inspect_design", "not-json"]) == 2
    assert sc.main(["--call", "inspect_design", "[1, 2]"]) == 2
    bad_batch = tmp_path / "bad.json"
    bad_batch.write_text('{"not": "a list"}', encoding="utf-8")
    assert sc.main(["--batch", str(bad_batch)]) == 2
