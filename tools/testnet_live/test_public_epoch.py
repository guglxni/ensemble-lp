import copy
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from tools.testnet_live import lane, public_epoch, public_router

HOOK = "0x" + "11" * 20
ROUTER = "0x" + "22" * 20
TOKEN0 = "0x" + "33" * 20
TOKEN1 = "0x" + "44" * 20
PUBLIC = "0x" + "55" * 20
POOL = "0x" + "66" * 32

RAW = {
    "schema": public_epoch.CONFIG_SCHEMA,
    "lane": "base-sepolia",
    "hookVersion": "open-roster-v2",
    "hook": HOOK, "router": ROUTER, "token0": TOKEN0, "token1": TOKEN1, "publicSwapRouter": PUBLIC, "poolId": POOL,
    "script": "script/PublicDemo.s.sol:PublicDemo",
    "stages": [
        {"name": "reset", "signature": "resetEpoch()", "expectPhase": [5]},
        {"name": "open", "signature": "openEpoch()", "minPhase": 1},
        {"name": "commit-a", "signature": "commitA()", "before": "commitDeadline"},
        {"name": "begin-reveal", "signature": "beginReveal()", "waitUntil": "commitDeadline"},
        {"name": "lock", "signature": "lockCohort()", "waitUntil": "revealDeadline"},
        {"name": "apply", "signature": "applyAllocation()", "waitUntil": "revealDeadline+1", "minPhase": 3,
         "script": "script/Other.s.sol:Other", "capture": {"LIVE_PLAN": "bytes:LIVE_PLAN"}},
    ],
}


def raw(**overrides) -> dict:
    value = copy.deepcopy(RAW)
    value.update(overrides)
    return value


class ConfigTests(unittest.TestCase):
    def test_valid_config_is_hook_agnostic(self):
        config = public_epoch.parse_config(raw())
        self.assertEqual(config.hook, HOOK)
        self.assertEqual(config.script, "script/PublicDemo.s.sol:PublicDemo")
        self.assertEqual(config.windows, public_epoch.DEFAULT_WINDOWS)
        self.assertEqual(config.state_signature, lane.STATE_SIG)
        self.assertFalse(config.owner_approved)
        self.assertEqual(config.stages[-1].script, "script/Other.s.sol:Other")

    def test_default_windows_keep_the_epoch_active_for_eleven_days(self):
        windows = public_epoch.DEFAULT_WINDOWS
        self.assertEqual((windows["commit"], windows["reveal"], windows["grace"]), (300, 300, 30))
        self.assertEqual(windows["observation"], 10 * 86400)
        self.assertEqual(windows["closeCap"], 11 * 86400 + 0)
        self.assertGreater(windows["closeCap"], windows["observation"])

    def test_rejects_bad_inputs(self):
        for bad in (
            raw(schema="nope"), raw(lane="mainnet"), raw(hook="0x12"), raw(poolId="0x12"),
            raw(token0=TOKEN1, token1=TOKEN0), raw(script="../evil.sol:X"), raw(script="script/A.s.sol"),
            raw(stages=[]), raw(windows={"commit": 300, "reveal": 300, "activation": 500, "closeCap": 950400}),
            raw(windows={"observation": 2_000_000}), raw(windows={"commit": 0}), raw(windows={"unknown": 1}),
            raw(stateFields=["phase"]),
        ):
            with self.assertRaises(public_epoch.ConfigError, msg=str(bad)[:80]):
                public_epoch.parse_config(bad)

    def test_rejects_bad_stages(self):
        for stage in (
            {"name": "x", "signature": "resetEpoch(uint256)"}, {"name": "x", "signature": "a()", "waitUntil": "bogus"},
            {"name": "x", "signature": "a()", "waitUntil": "commitDeadline+x"}, {"name": "x", "signature": "a()", "before": "nope"},
            {"name": "x", "signature": "a()", "minPhase": 9}, {"name": "x", "signature": "a()", "script": "x.sol:Y"},
        ):
            with self.assertRaises(public_epoch.ConfigError, msg=str(stage)):
                public_epoch.parse_config(raw(stages=[stage]))
        duplicate = [{"name": "x", "signature": "a()"}, {"name": "x", "signature": "b()"}]
        with self.assertRaises(public_epoch.ConfigError):
            public_epoch.parse_config(raw(stages=duplicate))

    def test_custom_state_layout_is_accepted(self):
        fields = lane.STATE_FIELDS + ["rosterMode"]
        config = public_epoch.parse_config(raw(stateFields=fields, stateSignature="getState()(custom)"))
        self.assertEqual(config.state_fields[-1], "rosterMode")
        self.assertEqual(config.state_signature, "getState()(custom)")


class PlanTests(unittest.TestCase):
    def test_wait_expressions(self):
        state = {"commitDeadline": 1000, "revealDeadline": 1300}
        self.assertEqual(public_epoch.resolve_wait("commitDeadline", state), 1000)
        self.assertEqual(public_epoch.resolve_wait("revealDeadline+1", state), 1301)
        with self.assertRaises(public_epoch.ConfigError):
            public_epoch.parse_wait("now+5")

    def test_plan_lines_mention_every_stage_and_guard(self):
        lines = public_epoch.plan_lines(public_epoch.parse_config(raw()))
        self.assertEqual(len(lines), 1 + len(RAW["stages"]))
        self.assertIn("expect=FINALIZED", lines[1])
        self.assertIn("wait>=revealDeadline+1", lines[-1])
        self.assertIn("script=script/Other.s.sol:Other", lines[-1])

    def test_env_carries_addresses_and_windows(self):
        env = public_epoch.PublicEpochRun.env_for(public_epoch.parse_config(raw(extraEnv={"LIVE_X": 7})))
        self.assertEqual(env["LIVE_HOOK"], HOOK)
        self.assertEqual(env["LIVE_PUBLIC_ROUTER"], PUBLIC)
        self.assertEqual(env["LIVE_OBSERVATION_SECONDS"], "864000")
        self.assertEqual(env["LIVE_CLOSE_CAP_SECONDS"], "950400")
        self.assertEqual(env["LIVE_X"], "7")


class OutputTests(unittest.TestCase):
    def test_public_demo_document_has_exactly_the_frontend_schema(self):
        config = public_epoch.parse_config(raw(notes="n"))
        state = {"epoch": 2, "openedAt": 10, "observationStartedAt": 20, "observationEndsAt": 30, "fixedCloseCap": 40}
        document = public_epoch.render_public_demo(config, state)
        self.assertEqual(
            list(document),
            ["schema", "chainId", "publicSwapRouter", "hook", "router", "poolId", "token0", "token1", "epoch", "openedAt",
             "observationStartedAt", "observationEndsAt", "fixedCloseCap", "faucet", "notes"],
        )
        self.assertEqual(document["schema"], "ensemblelp-public-demo/v1")
        self.assertEqual(document["chainId"], 84532)
        self.assertEqual(document["faucet"], {"mint": "mint(address,uint256)", "maxPerCallWei": "1000000000000000000000"})
        self.assertEqual(document["epoch"], 2)


class CliTests(unittest.TestCase):
    def _config_file(self, **overrides):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "config.json"
        path.write_text(json.dumps(raw(**overrides)))
        return path

    def test_plan_prints_and_never_touches_wallets(self):
        path = self._config_file()
        out = io.StringIO()
        with mock.patch.object(public_epoch, "Wallets", side_effect=AssertionError("wallets must not be opened")):
            with redirect_stdout(out):
                self.assertEqual(public_epoch.main(["--config", str(path), "--plan"]), 0)
        self.assertIn("open-roster-v2", out.getvalue())

    def test_live_requires_explicit_owner_approval(self):
        path = self._config_file()
        err = io.StringIO()
        with mock.patch.object(public_epoch, "Wallets", side_effect=AssertionError("wallets must not be opened")):
            with redirect_stderr(err):
                self.assertEqual(public_epoch.main(["--config", str(path), "--live"]), 2)
        self.assertIn("ownerApproved", err.getvalue())

    def test_invalid_config_exits_nonzero(self):
        path = self._config_file(lane="mainnet")
        with redirect_stderr(io.StringIO()):
            self.assertEqual(public_epoch.main(["--config", str(path), "--plan"]), 2)


class RunGuardTests(unittest.TestCase):
    class FakeLane:
        def __init__(self, phase):
            self.phase, self.sent = phase, []
            self.live = False
            self.state = {"done": [], "env": {}, "txs": []}

        def done(self, name):
            return name in self.state["done"]

        def preflight(self):
            pass

        def epoch_state(self):
            return {"phase": self.phase, "commitDeadline": 0, "epoch": 1}

        def script_stage(self, *args, **kwargs):
            self.sent.append(args[0])

    def test_expect_phase_blocks_a_hook_that_is_mid_lifecycle(self):
        config = public_epoch.parse_config(raw())
        fake = self.FakeLane(phase=3)
        with self.assertRaises(lane.LaneError) as caught:
            public_epoch.PublicEpochRun(config, fake).run()
        self.assertIn("refusing to touch it", str(caught.exception))
        self.assertEqual(fake.sent, [])


class RouterHelperTests(unittest.TestCase):
    def test_normalize_address(self):
        self.assertEqual(public_router.normalize_address("0xABCDEF" + "0" * 34), "0xabcdef" + "0" * 34)
        self.assertEqual(public_router.normalize_address("0x" + "00" * 12 + "ab" * 20), "0x" + "ab" * 20)

    def test_script_and_stage_names(self):
        self.assertTrue(public_router.SCRIPT.startswith("script/DeployPublicSwapRouter.s.sol:"))
        self.assertTrue((lane.PROTOCOL / "script" / "DeployPublicSwapRouter.s.sol").is_file())


if __name__ == "__main__":
    unittest.main()
