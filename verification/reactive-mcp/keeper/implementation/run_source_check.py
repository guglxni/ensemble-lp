#!/usr/bin/env python3
"""Run the public Reactive MCP source diagnostic and retain exact inputs/outputs."""
import datetime
import hashlib
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
OUT = pathlib.Path(__file__).resolve().parent

def main() -> int:
    revision, kind, *relative_files = sys.argv[1:]
    if kind not in {"reactive", "callback"} or not relative_files:
        raise SystemExit("usage: run_source_check.py REVISION reactive|callback SOURCE...")
    files = []
    chunks = []
    for relative in relative_files:
        path = ROOT / relative
        raw = path.read_bytes()
        text = raw.decode("utf-8")
        files.append({"path": relative, "sha256": hashlib.sha256(raw).hexdigest()})
        chunks.append(f"// FILE: {relative}\n{text}")
    source = "\n".join(chunks)
    args = json.dumps({"source": source, "kind": kind}, separators=(",", ":"))
    command = ["npx", "--yes", "mcporter", "call", "https://mcp.rnk.dev/mcp.check_rc_source", "--args", args, "--output", "json"]
    completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, timeout=180)
    record = {
        "revision": revision,
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "tool": "check_rc_source",
        "transport": "mcporter ad-hoc https://mcp.rnk.dev/mcp",
        "kind": kind,
        "files": files,
        "source_sha256": hashlib.sha256(source.encode()).hexdigest(),
        "exit_code": completed.returncode,
        "raw_stdout": completed.stdout,
        "raw_stderr": completed.stderr,
        "diagnostic_only": True,
        "secrets_sent": False,
    }
    try:
        record["parsed_stdout"] = json.loads(completed.stdout)
    except json.JSONDecodeError:
        record["parsed_stdout"] = None
    destination = OUT / f"{revision}-{kind}-check.json"
    destination.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"artifact": str(destination), "exit_code": completed.returncode, "stdout": completed.stdout[:4000], "stderr": completed.stderr[:1000]}, indent=2))
    return completed.returncode

if __name__ == "__main__":
    raise SystemExit(main())
