# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Synchronous stdio MCP client for SolidCraft (`solidcraft-cli.exe mcp`).

Sends JSON-RPC tool calls strictly one at a time, waiting for each response ID
before sending the next request so CAD mutations commit in deterministic order.

Run:
  uv run sc_mcp.py --call inspect_design '{}'
  uv run sc_mcp.py --batch calls.json --allow-path 'C:\\Users\\<user>\\AppData\\Local\\Temp\\sc'

Exit codes:
  0  all MCP tool calls succeeded
  1  an MCP call returned a protocol or tool error
  2  usage error (bad arguments, invalid JSON, or missing batch file)
  3  nothing was checked (empty call list)
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

DEFAULT_CLI = os.environ.get(
    "SOLIDCRAFT_CLI",
    "/mnt/c/Program Files/SolidCraft/solidcraft-cli.exe",
)

ToolCall = tuple[str, dict[str, Any]]


def call_mcp(
    tool_calls: Sequence[ToolCall],
    allow_paths: Sequence[str] | None = None,
    *,
    cli: Sequence[str] | None = None,
    timeout: int = 180,
) -> tuple[list[dict[str, Any]], str]:
    """Run ``[(tool_name, arguments), ...]`` sequentially over one MCP session."""
    cmd = list(cli) if cli is not None else [DEFAULT_CLI, "mcp"]
    if allow_paths:
        for path in allow_paths:
            cmd.extend(["--allow-path", path])

    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
    )
    assert proc.stdin is not None and proc.stdout is not None and proc.stderr is not None

    def send_and_recv(req: dict[str, Any]) -> dict[str, Any] | None:
        assert proc.stdin is not None and proc.stdout is not None
        proc.stdin.write(json.dumps(req) + "\n")
        proc.stdin.flush()
        rid = req.get("id")
        if rid is None:
            return None
        while True:
            line = proc.stdout.readline()
            if not line:
                return {"error": {"code": -1, "message": "EOF waiting for response"}}
            stripped = line.strip()
            if not stripped.startswith("{"):
                continue
            obj: dict[str, Any] = json.loads(stripped)
            if obj.get("id") == rid:
                return obj

    send_and_recv(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "solidcraft-3d-print-skill", "version": "1.0"},
            },
        }
    )
    send_and_recv({"jsonrpc": "2.0", "method": "notifications/initialized"})

    results: list[dict[str, Any]] = []
    for idx, (name, args) in enumerate(tool_calls, start=2):
        resp = send_and_recv(
            {
                "jsonrpc": "2.0",
                "id": idx,
                "method": "tools/call",
                "params": {"name": name, "arguments": args},
            }
        )
        assert resp is not None
        results.append(resp)

    proc.stdin.close()
    err = proc.stderr.read()
    proc.wait(timeout=timeout)
    return results, err


def has_errors(results: Sequence[dict[str, Any]]) -> bool:
    """Return True if any JSON-RPC response reports a protocol or tool error."""
    for response in results:
        if "error" in response and not isinstance(response.get("result"), dict):
            return True
        res = response.get("result")
        if isinstance(res, dict) and res.get("isError", False):
            return True
    return False


def print_results(
    results: Sequence[dict[str, Any]],
    save_images_dir: str | Path | None = None,
    prefix: str = "shot",
) -> list[Path]:
    """Print text responses and optionally decode returned PNG images."""
    saved: list[Path] = []
    out_dir = Path(save_images_dir) if save_images_dir is not None else None
    for i, response in enumerate(results):
        if "error" in response and not isinstance(response.get("result"), dict):
            print(f"[Call {i}] RPC ERROR: {response['error']}")
            continue
        res = response.get("result", {})
        tag = "ERROR" if isinstance(res, dict) and res.get("isError", False) else "OK"
        contents = res.get("content", []) if isinstance(res, dict) else []
        for j, content in enumerate(contents):
            ctype = content.get("type")
            if ctype == "text":
                txt = str(content.get("text", ""))
                if len(txt) > 3500:
                    print(f"[Call {i} {tag}]:\n{txt[:3500]}\n... (truncated {len(txt)} chars)")
                else:
                    print(f"[Call {i} {tag}]:\n{txt}")
            elif ctype == "image" and out_dir is not None:
                out_dir.mkdir(parents=True, exist_ok=True)
                img_path = out_dir / f"{prefix}_{i}_{j}.png"
                img_path.write_bytes(base64.b64decode(content["data"]))
                saved.append(img_path)
                print(f"[Call {i} IMAGE saved]: {img_path}")
    return saved


def _parse_calls(
    raw_calls: Sequence[Sequence[str]] | None,
    batch_file: Path | None,
) -> list[ToolCall]:
    calls: list[ToolCall] = []
    if batch_file is not None:
        raw = json.loads(batch_file.read_text(encoding="utf-8"))
        if not isinstance(raw, list):
            raise ValueError("batch file must contain a JSON list of [tool_name, args_dict] pairs")
        for item in raw:
            if not isinstance(item, list) or len(item) != 2 or not isinstance(item[0], str):
                raise ValueError(f"invalid batch entry: {item!r}")
            if not isinstance(item[1], dict):
                raise ValueError(f"tool arguments must be a JSON object: {item!r}")
            calls.append((item[0], item[1]))
    for pair in raw_calls or []:
        name, raw_args = pair[0], pair[1]
        parsed = json.loads(raw_args)
        if not isinstance(parsed, dict):
            raise ValueError(f"arguments for {name!r} must be a JSON object")
        calls.append((name, parsed))
    return calls


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--call",
        nargs=2,
        action="append",
        metavar=("TOOL", "ARGS_JSON"),
        help="Add one MCP tool call (repeatable; executed in order).",
    )
    parser.add_argument(
        "--batch",
        type=Path,
        help="Path to a JSON file containing [[tool_name, args_dict], ...].",
    )
    parser.add_argument(
        "--allow-path",
        action="append",
        default=[],
        help="Windows path passed via --allow-path to solidcraft-cli.exe.",
    )
    parser.add_argument(
        "--save-images",
        type=Path,
        help="Directory to write base64 PNG screenshots returned by MCP calls.",
    )
    parser.add_argument("--prefix", default="shot", help="Filename prefix for saved images.")
    parser.add_argument(
        "--cli",
        nargs="+",
        help="Override MCP server command (default: $SOLIDCRAFT_CLI mcp).",
    )
    parser.add_argument("--timeout", type=int, default=180, help="Process exit timeout in seconds.")
    parser.add_argument("--json", action="store_true", help="Print raw JSON responses.")
    args = parser.parse_args(argv)

    try:
        calls = _parse_calls(args.call, args.batch)
    except (OSError, ValueError, json.JSONDecodeError) as err:
        print(f"usage error: {err}", file=sys.stderr)
        return 2

    if not calls:
        print("nothing checked: pass --call or --batch", file=sys.stderr)
        return 3

    results, stderr = call_mcp(
        calls,
        allow_paths=args.allow_path,
        cli=args.cli,
        timeout=args.timeout,
    )
    if args.json:
        print(json.dumps({"results": results, "stderr": stderr}, indent=2))
    else:
        print_results(results, save_images_dir=args.save_images, prefix=args.prefix)
        if stderr.strip():
            print(stderr.strip(), file=sys.stderr)
    return 1 if has_errors(results) else 0


if __name__ == "__main__":
    sys.exit(main())
