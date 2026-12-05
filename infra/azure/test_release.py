"""Exercise the release script with a simulated Azure app and public ingress."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


RELEASE = Path(__file__).with_name("release.sh")
OLD_SHA = "a" * 40
NEW_SHA = "b" * 40
OLD_IMAGE = "registry.example/ensemblelp-demo@sha256:" + "a" * 64
NEW_IMAGE = "registry.example/ensemblelp-demo@sha256:" + "b" * 64

MOCK = r"""
import json
import os
from pathlib import Path
import sys

state_file = Path(os.environ["TEST_STATE"])
updates_file = state_file.with_name("updates")
state = json.loads(state_file.read_text())
mode = os.environ["TEST_MODE"]
old_sha = "a" * 40
new_sha = "b" * 40
name = Path(sys.argv[0]).name

if name == "git":
    print((old_sha if mode == "stale" else new_sha) + "\trefs/heads/main")
elif name == "curl":
    print(json.dumps({"revision": old_sha}))
elif name == "az":
    if sys.argv[2] == "show":
        print(json.dumps(state))
    else:
        image = sys.argv[sys.argv.index("--image") + 1]
        suffix = sys.argv[sys.argv.index("--revision-suffix") + 1]
        with updates_file.open("a") as updates:
            updates.write(image + "\n")
        state.update(latest="demo--" + suffix, image=image)
        state_file.write_text(json.dumps(state))
elif name == "python3":
    source_sha = sys.argv[-1]
    failed_candidate = source_sha == new_sha and mode in {"rollback", "superseded"}
    if mode == "superseded":
        state["latest"] = "demo--manual-update"
        state_file.write_text(json.dumps(state))
    sys.exit(failed_candidate)
"""


class ReleaseTest(unittest.TestCase):
    def run_release(self, mode):
        with tempfile.TemporaryDirectory() as directory:
            scratch = Path(directory)
            mock = scratch / "mock"
            mock.write_text(f"#!{sys.executable}\n" + MOCK)
            mock.chmod(0o755)
            for name in ("git", "az", "curl", "python3"):
                (scratch / name).symlink_to(mock)
            state = scratch / "state.json"
            state.write_text(json.dumps({
                "latest": "demo--old", "ready": "demo--old", "image": OLD_IMAGE,
                "host": "demo.example", "mode": "Single",
            }))
            output = scratch / "output"
            env = {
                **os.environ,
                "PATH": f"{scratch}{os.pathsep}{os.environ['PATH']}",
                "AZURE_RESOURCE_GROUP": "demo-test",
                "AZURE_CONTAINER_APP": "demo",
                "GITHUB_RUN_ID": "42",
                "GITHUB_RUN_ATTEMPT": "1",
                "GITHUB_OUTPUT": str(output),
                "GITHUB_STEP_SUMMARY": str(scratch / "summary"),
                "TEST_STATE": str(state),
                "TEST_MODE": mode,
            }
            result = subprocess.run(
                ["bash", str(RELEASE), NEW_SHA, NEW_IMAGE], env=env,
                capture_output=True, text=True, timeout=10,
            )
            updates = scratch / "updates"
            return result, updates.read_text().splitlines() if updates.exists() else [], output.exists()

    def test_promotes_verified_image(self):
        result, updates, published = self.run_release("success")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(updates, [NEW_IMAGE])
        self.assertTrue(published)

    def test_restores_previous_image_after_failed_smoke(self):
        result, updates, published = self.run_release("rollback")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(updates, [NEW_IMAGE, OLD_IMAGE])
        self.assertIn("Restored and verified", result.stdout)
        self.assertFalse(published)

    def test_preserves_a_concurrent_manual_update(self):
        result, updates, _ = self.run_release("superseded")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(updates, [NEW_IMAGE])
        self.assertIn("candidate is not the latest", result.stderr)

    def test_skips_a_commit_that_is_no_longer_main(self):
        result, updates, _ = self.run_release("stale")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(updates, [])


if __name__ == "__main__":
    unittest.main()
