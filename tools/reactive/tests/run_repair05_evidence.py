"""Retain two actual-CLI synthetic runs per lane; never use a live transport.

Run from the repository root:
  python3 -m tools.reactive.tests.run_repair05_evidence --output /absolute/new/directory
"""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

from tools.reactive.canonical import dumps, loads, sha256
from tools.reactive.tests import test_cli_report as same
from tools.reactive.tests import test_monitor_repair03 as cross


class EvidenceRunner(unittest.TestCase):
    fixture_value = same.CliTests.fixture_value
    run_full_report = same.CliTests.run_full_report
    cross_chain_fixture = cross.CrossChainRepair03Tests.cross_chain_fixture
    run_cross_chain_report = cross.CrossChainRepair03Tests.run_cross_chain_report
    ethereum_proxy = cross.CrossChainRepair03Tests.ethereum_proxy

    def invoke(self, arguments):
        command = [sys.executable, "-m", "tools.reactive", *arguments]
        completed = subprocess.run(
            command, cwd=Path(__file__).resolve().parents[3],
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15, check=False,
        )
        self.commands.append({"argv": command, "exit": completed.returncode})
        return completed.returncode, completed.stdout, completed.stderr

    def generate(self, root):
        self.root = root
        self.fixture = root / "same-fixture.json"
        self.fixture.write_bytes(dumps(self.fixture_value()))
        self.commands = []
        lanes = []
        for name, chain_ids, run in (
            ("same-chain", [1301, 1301], self.run_full_report),
            ("lasna-ethereum", [5318007, 11155111], self.run_cross_chain_report),
        ):
            first = run(root / f"{name}-one")
            second = run(root / f"{name}-two")
            self.assertEqual(first[0], second[0])
            self.assertEqual(first[1], second[1])
            self.assertEqual(len(first[2]["components"]), 7)
            self.assertEqual(first[2]["findings"], [])
            self.assertEqual(first[2]["verdict"], "OK")
            self.assertEqual(first[2]["mode"], "synthetic")
            reports = []
            for suffix in ("one", "two"):
                run_root = root / f"{name}-{suffix}"
                paths = sorted(run_root.glob("*/result.json"))
                self.assertEqual(len(paths), 8)
                report_paths = [path for path in paths if loads(path.read_bytes())["kind"] == "reactive-monitor-report"]
                self.assertEqual(len(report_paths), 1)
                reports.append(str(report_paths[0].relative_to(root)))
            check = next(c for c in first[2]["research_checks"] if c["id"] == "conditional-callback-atomicity")
            lanes.append({
                "name": name, "chains": chain_ids, "runs": 2, "mode": "synthetic", "verdict": "OK",
                "report_sha256": sha256(first[0]), "summary_sha256": sha256(first[1]),
                "report_paths": reports, "delay_blocks": check["delay_blocks"], "delay_seconds": check["delay_seconds"],
            })
        self.assertEqual(len(self.commands), 32)
        self.assertTrue(all(command["exit"] == 0 for command in self.commands))
        result = {"schema_version": 1, "lanes": lanes, "commands": self.commands,
                  "command_count": len(self.commands), "all_exit_zero": True, "live_inputs_used": False}
        (root / "deterministic-results.json").write_bytes(dumps(result))
        print(json.dumps({"lanes": lanes, "command_count": len(self.commands),
                          "result_sha256": sha256(dumps(result))}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    root = args.output.absolute()
    if any(path.is_symlink() for path in (root, *root.parents)):
        parser.error("output must have no symlinked ancestors")
    root.mkdir(parents=True, exist_ok=False)
    EvidenceRunner().generate(root)


if __name__ == "__main__":
    main()
