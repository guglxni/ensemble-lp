"""Exact 39-stage, artifact, router, gas, and accounting controls."""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import unittest

from eth_utils import keccak

from tools.testnet import artifacts as a
from tools.testnet import manifest as m
from tools.testnet import plan as p


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "verification/testnet-readiness/ethereum-sepolia/router-abi/design-06"
EXAMPLE_PATH = ROOT / "verification/HOOK-7-ETHEREUM-SEPOLIA-PROPOSED-EXAMPLE-06.json"


def fixture():
    document = m.load_json(EXAMPLE_PATH)
    artifacts = {
        name: a.load_artifact(ROOT / record["retained"]["path"])
        for name, record in document["artifacts"].items()
    }
    return document, artifacts


class ArtifactTests(unittest.TestCase):
    def test_all_retained_artifact_hashes_and_zero_linked_templates(self):
        document, artifacts = fixture()
        records = {}
        for name, artifact in artifacts.items():
            retained = document["artifacts"][name]["retained"]
            self.assertEqual(a.artifact_file_sha256(artifact), retained["sha256"])
            self.assertEqual(a.abi_sha256(artifact), retained["abiSha256"])
            self.assertEqual(hashlib.sha256(a.zero_linked_template(artifact["bytecode"])).hexdigest(), retained["creationTemplateSha256"])
            self.assertEqual(hashlib.sha256(a.zero_linked_template(artifact["deployedBytecode"])).hexdigest(), retained["runtimeTemplateSha256"])
            records[name] = {key: retained[key] for key in a.ARTIFACT_ROOT_FIELDS}
        self.assertEqual(a.artifact_set_root(records), document["reviewBinding"]["retainedArtifactSetRootSha256"])

    def test_linking_rejects_overlap_unresolved_and_out_of_bounds(self):
        bytecode = {"object": "0x" + "00" * 50, "linkReferences": {"x.sol": {"X": [{"start": 2, "length": 20}]}}}
        self.assertEqual(a.link_bytecode(bytecode, {"X": "0x" + "11" * 20})[2:22], b"\x11" * 20)
        for refs in (
            {"x.sol": {"Missing": [{"start": 2, "length": 20}]}},
            {"x.sol": {"X": [{"start": 2, "length": 20}, {"start": 3, "length": 20}]}},
            {"x.sol": {"X": [{"start": 40, "length": 20}]}},
            {"x.sol": {"X": [{"start": 2, "length": 19}]}},
        ):
            with self.subTest(refs=refs), self.assertRaises(a.ArtifactError):
                a.link_bytecode({"object": bytecode["object"], "linkReferences": refs}, {"X": "0x" + "11" * 20})

    def test_create_and_create2_predictions_match_frozen_deployments(self):
        document, artifacts = fixture()
        for stage in document["stages"]:
            if not stage["operation"].startswith("deploy-"):
                continue
            name = stage["typedOperation"]["artifact"]
            creation = a.creation_input(artifact=artifacts[name], deployments=document["deployments"], constructor_args=stage["typedOperation"]["constructorArgs"])
            deployment = document["deployments"][name]
            self.assertEqual(hashlib.sha256(creation).hexdigest(), deployment["creationInputSha256"])
            if deployment["kind"] == "CREATE":
                predicted = a.create_address(stage["from"], int(stage["nonce"]))
            else:
                predicted = a.create2_address(stage["typedOperation"]["factory"], stage["typedOperation"]["salt"], creation)
            self.assertEqual(predicted.lower(), deployment["address"].lower())

    def test_runtime_reconstruction_masks_only_declared_immutables(self):
        artifact = {
            "deployedBytecode": {
                "object": "0x0102030405",
                "linkReferences": {},
                "immutableReferences": {"7": [{"start": 2, "length": 1}]},
            }
        }
        result = a.reconstruct_runtime(artifact, "0x0102ff0405", {})
        self.assertTrue(result["matches"])
        self.assertEqual(result["immutableSpans"][0]["value"], "0xff")
        with self.assertRaises(a.ArtifactError):
            a.reconstruct_runtime(artifact, "0x0102ff04aa", {})


class StagePlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document, cls.artifacts = fixture()
        cls.planner = p.Planner(cls.document, cls.artifacts)

    def test_exact_39_stage_graph_roles_nonces_and_public_private_split(self):
        stages = self.planner.validate_stages()
        self.assertEqual(len(stages), 39)
        self.assertEqual([stage["id"] for stage in stages], [row[0] for row in p.EXPECTED_STAGES])
        self.assertEqual([(s["operation"], s["senderRole"]) for s in stages], [(row[1], row[2]) for row in p.EXPECTED_STAGES])
        self.assertEqual([int(s["nonce"]) for s in stages if s["senderRole"] == "deployer"], list(range(1000, 1035)))
        self.assertEqual(len([s for s in stages if s["expectedCalldata"]["encoding"] == "hex"]), 37)
        self.assertEqual([s["id"] for s in stages if s["expectedCalldata"]["encoding"] == "private-domain-hash"], ["S29.revealA", "S30.revealB"])

    def test_every_public_stage_reencodes_to_exact_frozen_calldata(self):
        for stage in self.document["stages"]:
            if stage["expectedCalldata"]["encoding"] != "hex":
                continue
            with self.subTest(stage=stage["id"]):
                transaction = self.planner.build_transaction(stage["id"])
                expected = stage["expectedCalldata"]["data"]
                self.assertEqual(transaction["data"], expected)
                self.assertEqual(transaction["from"], stage["from"])
                self.assertEqual(transaction["to"], stage["to"])
                self.assertEqual(transaction["nonce"], int(stage["nonce"]))
                self.assertEqual(transaction["value"], 0)
                self.assertEqual(hashlib.sha256(bytes.fromhex(expected[2:])).hexdigest(), stage["expectedCalldata"]["sha256"])
                self.assertEqual("0x" + keccak(bytes.fromhex(expected[2:])).hex(), stage["expectedCalldata"]["keccak256"])

    def test_router_positive_and_negative_exact_calldata_fixtures(self):
        fixtures = m.load_json(ROOT / "verification/testnet-readiness/ethereum-sepolia/router-abi/router-calldata-fixtures.json")
        positives = [row for row in fixtures["fixtures"] if row["acceptedByFrozenPolicy"]]
        for index, row in enumerate(positives):
            values = fixtures["fixtureValues"]
            pool = {key: values[key] for key in ("currency0", "currency1", "fee", "tickSpacing")}
            typed = {key: values[key] for key in ("amountIn", "amountOutMinimum", "deadline")}
            typed["zeroForOne"] = index == 0
            encoded = p.encode_universal_router_swap(pool, values["hooks"], typed)
            self.assertEqual(encoded, row["calldata"])
            self.assertEqual(len(bytes.fromhex(encoded[2:])), row["calldataBytes"])
        positive_bytes = {row["calldata"] for row in positives}
        for row in fixtures["fixtures"]:
            if not row["acceptedByFrozenPolicy"]:
                with self.subTest(negative=row["name"]):
                    self.assertNotIn(row["calldata"], positive_bytes)
                    with self.assertRaises(p.PlanError):
                        p.require_expected_calldata(row["calldata"], row["calldata"], positive_bytes)

    def test_private_reveal_hashes_match_without_public_raw_calldata(self):
        canaries = m.load_json(BASE / "synthetic-reveal-canaries.json")["canaries"]
        for stage, canary in zip((self.planner.stage("S29.revealA"), self.planner.stage("S30.revealB")), canaries, strict=True):
            private = self.planner.build_private_reveal(stage["id"], canary["salt"], expected=canary)
            self.assertEqual(hashlib.sha256(bytes.fromhex(private[2:])).hexdigest(), canary["sha256"])
            self.assertEqual("0x" + keccak(bytes.fromhex(private[2:])).hex(), canary["keccak256"])
            public = self.planner.public_transaction(stage["id"])
            self.assertNotIn("data", public)
            self.assertNotIn(canary["salt"][2:], json.dumps(public))
            self.assertNotIn(canary["rawCalldata"][2:], json.dumps(public))

    def test_stage_drift_wrong_recipient_and_six_field_policy_fail(self):
        with self.assertRaises(p.PlanError):
            self.planner.build_transaction("S99.unknown")
        mutant = copy.deepcopy(self.document)
        mutant["stages"][32]["typedOperation"]["recipient"] = mutant["signers"]["curatorA"]["address"]
        with self.assertRaises(p.PlanError):
            p.Planner(mutant, self.artifacts).build_transaction("S33.swapZeroForOne")
        self.assertIsNone(self.document["universalRouter"]["minHopPriceX36"])
        self.assertEqual(self.document["universalRouter"]["exactInputSingleType"], p.EXACT_INPUT_SINGLE_TYPE)


class PolicyMathTests(unittest.TestCase):
    def test_fee_and_gas_formula_and_caps(self):
        policies = m.load_json(EXAMPLE_PATH)["policies"]
        result = p.compute_gas_fees(
            estimated_gas=100_000,
            base_fee=8,
            suggested_priority_fee=2,
            block_gas_limit=200_000_000,
            policies=policies,
        )
        self.assertEqual(result["priorityFeePerGas"], 6)
        self.assertEqual(result["maxFeePerGas"], 38)
        self.assertEqual(result["gasLimit"], 120_000)
        self.assertEqual(result["worstCaseCostWei"], 120_000 * 38)
        with self.assertRaises(p.PlanError):
            p.compute_gas_fees(estimated_gas=20_000_000, base_fee=8, suggested_priority_fee=2, block_gas_limit=200_000_000, policies=policies)
        with self.assertRaises(p.PlanError):
            p.compute_gas_fees(estimated_gas=100_000, base_fee=10**12, suggested_priority_fee=2, block_gas_limit=200_000_000, policies=policies)

    def test_role_budgets_include_remaining_cost_and_reserve(self):
        policies = m.load_json(EXAMPLE_PATH)["policies"]
        deployer_balance = 500_000 + int(policies["minDeployerRemainingWei"])
        p.require_role_budget("deployer", deployer_balance, 500_000, policies)
        with self.assertRaises(p.PlanError):
            p.require_role_budget("deployer", deployer_balance - 1, 500_000, policies)
        p.require_role_budget("curatorA", 20_000_000_000_000_000, 1, policies)
        with self.assertRaises(p.PlanError):
            p.require_role_budget("curatorA", 1, 2, policies)

    def test_operation_specific_payout_and_removal_min_out(self):
        document = m.load_json(EXAMPLE_PATH)
        for label in ("partialExit", "fullExit"):
            oracle = document["lifecycle"][label]["independentOracle"]
            result = p.validate_exit_oracle(oracle)
            self.assertEqual(result["policy"], "PRINCIPAL_PLUS_CASH_99_PERCENT_EXCLUDING_FEES_AND_DONATIONS")
            for token in (0, 1):
                expected = int(oracle[f"reductionPrincipal{token}"]) + int(oracle[f"cashClaimPay{token}"])
                self.assertEqual(int(oracle[f"minToken{token}Out"]), expected * 99 // 100)
        removal = document["lifecycle"]["removeFiveRange"]["independentOracle"]
        p.validate_removal_oracle(removal)
        bad = copy.deepcopy(removal)
        bad["minToken0Out"] = str(int(bad["taken0"]) * 99 // 100 + 1)
        with self.assertRaises(p.PlanError):
            p.validate_removal_oracle(bad)

    def test_exact_900_second_observation_receipt_relation(self):
        config = m.load_json(EXAMPLE_PATH)["lifecycle"]["config"]
        receipt = {"applyTimestamp": config["activationDeadline"], "observationStartedAt": config["activationDeadline"], "observationEndsAt": config["activationDeadline"] + 900}
        p.validate_observation(config, receipt)
        for field in ("applyTimestamp", "observationStartedAt", "observationEndsAt"):
            with self.subTest(field=field):
                bad = dict(receipt)
                bad[field] += 1
                with self.assertRaises(p.PlanError):
                    p.validate_observation(config, bad)

    def test_topological_deployment_order_is_exact(self):
        document = m.load_json(EXAMPLE_PATH)
        self.assertEqual([row["name"] for row in document["libraries"]], p.LIBRARY_ORDER)
        self.assertEqual(p.deployment_order(document), [stage["id"] for stage in document["stages"] if stage["operation"].startswith("deploy-")])
        mutant = copy.deepcopy(document)
        mutant["stages"][3]["dependsOn"] = []
        with self.assertRaises(p.PlanError):
            p.Planner(mutant, {}).validate_stages()


class FrozenCrossFieldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document, cls.artifacts = fixture()

    def test_complete_offline_freeze_counts_and_domain_hashes(self):
        result = p.validate_freeze(self.document, self.artifacts)
        self.assertEqual(result["stages"], 39)
        self.assertEqual(result["publicCalldata"], 37)
        self.assertEqual(result["privateRevealHashes"], 2)
        self.assertEqual(result["artifacts"], 12)
        self.assertEqual(result["chainId"], 11155111)

    def test_role_pool_grid_rows_and_forecast_mutations_fail(self):
        mutations = (
            ("owner", lambda d: d["roles"].__setitem__("owner", d["signers"]["curatorA"]["address"])),
            ("weights", lambda d: d["roles"]["weights"].__setitem__(0, "1")),
            ("currency-order", lambda d: d["pool"].__setitem__("currency0", d["pool"]["currency1"])),
            ("pool-id", lambda d: d["pool"].__setitem__("poolId", "0x" + "00" * 32)),
            ("grid", lambda d: d["pool"].__setitem__("gridHash", "0x" + "00" * 32)),
            ("rows", lambda d: d["lifecycle"].__setitem__("currentRowsHash", "0x" + "00" * 32)),
            ("forecast", lambda d: d["lifecycle"]["forecastA"]["qWad"].__setitem__(0, "0")),
            ("residual", lambda d: d["lifecycle"]["removeFiveRange"].__setitem__("rows", d["lifecycle"]["currentRows"])),
        )
        for label, mutate in mutations:
            with self.subTest(label=label):
                mutant = copy.deepcopy(self.document)
                mutate(mutant)
                with self.assertRaises(p.PlanError):
                    p.validate_freeze(mutant, self.artifacts)

    def test_commitment_domain_binds_role_forecast_and_salt(self):
        canary = m.load_json(BASE / "synthetic-reveal-canaries.json")["canaries"][0]
        forecast = self.document["lifecycle"]["forecastA"]
        commitment = p.compute_commitment(self.document, "curatorA", forecast["qWad"], canary["salt"])
        self.assertRegex(commitment, r"^0x[0-9a-f]{64}$")
        changed_q = list(forecast["qWad"])
        changed_q[0], changed_q[1] = changed_q[1], changed_q[0]
        self.assertNotEqual(p.compute_commitment(self.document, "curatorA", changed_q, canary["salt"]), commitment)
        self.assertNotEqual(p.compute_commitment(self.document, "curatorB", forecast["qWad"], canary["salt"]), commitment)
        self.assertNotEqual(p.compute_commitment(self.document, "curatorA", forecast["qWad"], "0x" + "bb" * 32), commitment)


if __name__ == "__main__":
    unittest.main()
