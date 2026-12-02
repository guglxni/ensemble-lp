#!/usr/bin/env python3
"""Read-only Reactive MCP capture helper for the Lasna testnet task (no keys, no transactions)."""
import datetime, hashlib, json, pathlib, subprocess, sys
OUT = pathlib.Path(sys.argv[1]); tool = sys.argv[2]; subject = sys.argv[3]; args = sys.argv[4]
ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
cmd = ["npx", "--yes", "mcporter", "call", f"https://mcp.rnk.dev/mcp.{tool}", "--args", args, "--output", "json"]
p = subprocess.run(cmd, text=True, capture_output=True, timeout=240)
base = OUT / f"{ts}_{tool}_{subject}"
(base.with_suffix(".json")).write_text(p.stdout)
(base.with_suffix(".stderr")).write_text(p.stderr)
(base.with_suffix(".exit")).write_text(f"{p.returncode}\ncommand: mcporter call https://mcp.rnk.dev/mcp.{tool} --args <{len(args)} bytes sha256 {hashlib.sha256(args.encode()).hexdigest()}>\n")
(base.with_suffix(".sha256")).write_text(hashlib.sha256(p.stdout.encode()).hexdigest() + "\n")
try:
    d = json.loads(p.stdout); print(tool, p.returncode, d.get("verdict"), d.get("confidence"), d.get("summary", "")[:200])
except Exception as e:
    print(tool, p.returncode, "unparsed", p.stdout[:300], p.stderr[:300])
