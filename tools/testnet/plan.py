"""Exact 39-stage transaction construction and reviewed policy arithmetic."""
from __future__ import annotations

import hashlib
from typing import Any

from eth_abi import encode as abi_encode
from eth_utils import keccak

from . import artifacts as artifact_support
from .manifest import ManifestError, parse_hex, parse_uint


CHAIN_ID = 11155111
EXACT_INPUT_SINGLE_TYPE = "((address,address,uint24,int24,address),bool,uint128,uint128,bytes)"
EXECUTE_SIGNATURE = "execute(bytes,bytes[],uint256)"
LIBRARY_ORDER = [
    "ForecastValidation", "FiveRangeAllocationExecution", "DirectExitExecution",
    "DirectExitLegacy", "DirectExitEvidenceLib", "DirectExitComparatorMath",
]
EXPECTED_STAGES = [
    ("S01.libraryForecast", "deploy-library", "deployer"),
    ("S02.libraryFiveRange", "deploy-library", "deployer"),
    ("S03.libraryDirectExitExecution", "deploy-library", "deployer"),
    ("S04.libraryDirectExitLegacy", "deploy-library", "deployer"),
    ("S05.libraryDirectExitEvidence", "deploy-library", "deployer"),
    ("S06.libraryDirectExitComparatorMath", "deploy-library", "deployer"),
    ("S07.tokenA", "deploy-token", "deployer"),
    ("S08.tokenB", "deploy-token", "deployer"),
    ("S09.router", "deploy-router", "deployer"),
    ("S10.scoring", "deploy-scoring", "deployer"),
    ("S11.hook", "deploy-hook", "deployer"),
    ("S12.setHook", "set-hook", "deployer"),
    ("S13.vault", "deploy-vault", "deployer"),
    ("S14.setVault", "set-vault", "deployer"),
    ("S15.initializePool", "initialize-pool", "deployer"),
    ("S16.mintA", "mint", "deployer"),
    ("S17.mintB", "mint", "deployer"),
    ("S18.approveVaultA", "approve-vault", "deployer"),
    ("S19.approveVaultB", "approve-vault", "deployer"),
    ("S20.approvePermit2A", "approve-permit2", "deployer"),
    ("S21.approvePermit2B", "approve-permit2", "deployer"),
    ("S22.permit2RouterA", "permit2-approve-router", "deployer"),
    ("S23.permit2RouterB", "permit2-approve-router", "deployer"),
    ("S24.deposit", "deposit", "deployer"),
    ("S25.openEpoch", "open-epoch", "deployer"),
    ("S26.commitA", "commit", "curatorA"),
    ("S27.commitB", "commit", "curatorB"),
    ("S28.beginReveal", "begin-reveal", "deployer"),
    ("S29.revealA", "reveal", "curatorA"),
    ("S30.revealB", "reveal", "curatorB"),
    ("S31.lockCohort", "lock-cohort", "deployer"),
    ("S32.applyFiveRange", "apply-five-range", "deployer"),
    ("S33.swapZeroForOne", "swap", "deployer"),
    ("S34.swapOneForZero", "swap", "deployer"),
    ("S35.partialExit", "partial-exit", "deployer"),
    ("S36.requestClose", "request-close", "deployer"),
    ("S37.finalize", "finalize", "deployer"),
    ("S38.removeFiveRange", "remove-five-range", "deployer"),
    ("S39.fullExit", "full-exit", "deployer"),
]


class PlanError(ValueError):
    pass


def _ceil_mul_div(value: int, multiplier: int, divisor: int) -> int:
    return (value * multiplier + divisor - 1) // divisor


def _dotted(document: dict, path: str) -> Any:
    value = document
    for part in path.split("."):
        if not isinstance(value, dict) or part not in value:
            raise PlanError("typed reference is unavailable")
        value = value[part]
    return value


def encode_universal_router_swap(pool: dict, hook_address: str, typed: dict) -> str:
    if typed.get("signature", EXECUTE_SIGNATURE) != EXECUTE_SIGNATURE:
        raise PlanError("only three-argument execute is permitted")
    zero_for_one = typed["zeroForOne"]
    if not isinstance(zero_for_one, bool):
        raise PlanError("swap direction must be boolean")
    amount_in = parse_uint(typed["amountIn"], maximum=2**128 - 1)
    minimum = parse_uint(typed["amountOutMinimum"], maximum=2**128 - 1)
    if amount_in == 0 or minimum == 0:
        raise PlanError("swap amount and minimum must be nonzero")
    deadline = typed["deadline"]
    if isinstance(deadline, bool) or not isinstance(deadline, int) or deadline < 1:
        raise PlanError("invalid swap deadline")
    key = (pool["currency0"], pool["currency1"], pool["fee"], pool["tickSpacing"], hook_address)
    swap = (key, zero_for_one, amount_in, minimum, b"")
    input_currency = pool["currency0"] if zero_for_one else pool["currency1"]
    output_currency = pool["currency1"] if zero_for_one else pool["currency0"]
    params = [
        abi_encode([EXACT_INPUT_SINGLE_TYPE], [swap]),
        abi_encode(["address", "uint256"], [input_currency, amount_in]),
        abi_encode(["address", "uint256"], [output_currency, minimum]),
    ]
    inner = abi_encode(["bytes", "bytes[]"], [bytes.fromhex("060c0f"), params])
    outer = keccak(text=EXECUTE_SIGNATURE)[:4] + abi_encode(
        ["bytes", "bytes[]", "uint256"], [b"\x10", [inner], deadline]
    )
    return "0x" + outer.hex()


def require_expected_calldata(actual: str, expected: str, allowed: set[str] | frozenset[str]) -> None:
    if actual != expected or actual not in allowed:
        raise PlanError("calldata is not an exact accepted positive fixture")


class Planner:
    def __init__(self, document: dict, artifacts: dict[str, dict]):
        self.document = document
        self.artifacts = artifacts
        self._stages = {}

    def stage(self, stage_id: str) -> dict:
        if not self._stages:
            stages = self.document.get("stages", [])
            self._stages = {stage["id"]: stage for stage in stages}
            if len(self._stages) != len(stages):
                raise PlanError("duplicate stage ID")
        if stage_id not in self._stages:
            raise PlanError("unknown stage: " + stage_id)
        return self._stages[stage_id]

    def validate_stages(self) -> list[dict]:
        stages = self.document["stages"]
        if len(stages) != 39 or [(s["id"], s["operation"], s["senderRole"]) for s in stages] != EXPECTED_STAGES:
            raise PlanError("39-stage identity/operation/sender graph mismatch")
        for index, stage in enumerate(stages):
            expected_dependency = [] if index == 0 else [stages[index - 1]["id"]]
            if stage["dependsOn"] != expected_dependency:
                raise PlanError("linear stage dependency mismatch: " + stage["id"])
            signer = self.document["signers"][stage["senderRole"]]
            if stage["from"] != signer["address"] or stage["value"] != "0":
                raise PlanError("stage sender/value mismatch: " + stage["id"])
            parse_uint(stage["nonce"])
            expected = stage["expectedCalldata"]
            if expected["encoding"] == "hex":
                raw = parse_hex(expected["data"])
                if hashlib.sha256(raw).hexdigest() != expected["sha256"] or "0x" + keccak(raw).hex() != expected["keccak256"]:
                    raise PlanError("public calldata hash mismatch: " + stage["id"])
            elif expected["encoding"] == "private-domain-hash":
                if stage["operation"] != "reveal" or set(expected) != {"encoding", "domain", "sha256", "keccak256"} or expected["domain"] != "ensemblelp.ethereum-sepolia.reveal-calldata.v1":
                    raise PlanError("private reveal shape mismatch: " + stage["id"])
            else:
                raise PlanError("unknown calldata encoding")
        deployer_nonces = [int(stage["nonce"]) for stage in stages if stage["senderRole"] == "deployer"]
        if deployer_nonces != list(range(1000, 1035)):
            raise PlanError("deployer nonce sequence mismatch")
        expected_curator_nonces = {"S26.commitA": 0, "S27.commitB": 0, "S29.revealA": 1, "S30.revealB": 1}
        for stage_id, nonce in expected_curator_nonces.items():
            if int(self.stage(stage_id)["nonce"]) != nonce:
                raise PlanError("curator nonce mismatch: " + stage_id)
        libraries = self.document["libraries"]
        if [row["name"] for row in libraries] != LIBRARY_ORDER:
            raise PlanError("library deployment order mismatch")
        for index, row in enumerate(libraries):
            if row["stage"] != stages[index]["id"]:
                raise PlanError("library stage binding mismatch")
            expected_dependency = [] if index == 0 else [stages[index - 1]["id"]]
            if row["dependsOn"] != expected_dependency:
                raise PlanError("library stage dependency mismatch: " + row["name"])
        return stages

    def _check_expected(self, stage: dict, data: str) -> None:
        expected = stage["expectedCalldata"]
        if expected["encoding"] != "hex" or data != expected["data"]:
            raise PlanError("exact calldata mismatch: " + stage["id"])

    def _deployment(self, stage: dict) -> tuple[str | None, str]:
        typed = stage["typedOperation"]
        name = typed["artifact"]
        deployment = self.document["deployments"][name]
        creation = artifact_support.creation_input(
            artifact=self.artifacts[name], deployments=self.document["deployments"], constructor_args=typed["constructorArgs"]
        )
        if hashlib.sha256(creation).hexdigest() != deployment["creationInputSha256"] or deployment["artifact"] != name:
            raise PlanError("deployment creation identity mismatch: " + name)
        encoded_args = artifact_support.constructor_args(self.artifacts[name], typed["constructorArgs"])
        if "0x" + encoded_args.hex() != deployment["constructorArgs"]:
            raise PlanError("deployment constructor argument binding mismatch: " + name)
        if typed["kind"] == "CREATE2_FACTORY":
            if typed["salt"] != self.document["hook"]["salt"]:
                raise PlanError("Hook salt drift")
            data = parse_hex(typed["salt"]) + creation
            predicted = artifact_support.create2_address(typed["factory"], typed["salt"], creation)
            target = typed["factory"]
            if name != "EnsembleHook" or typed["factory"] != self.document["hook"]["factory"]:
                raise PlanError("CREATE2 is permitted only for the fixed Hook factory")
        elif typed["kind"] == "CREATE":
            data = creation
            predicted = artifact_support.create_address(stage["from"], int(stage["nonce"]))
            target = None
        else:
            raise PlanError("unknown deployment kind")
        if predicted.lower() != deployment["address"].lower() or deployment["kind"] != typed["kind"] or int(deployment["nonce"]) != int(stage["nonce"]):
            raise PlanError("predicted deployment address/nonce mismatch: " + name)
        if name == "EnsembleHook":
            hook = self.document["hook"]
            if "0x" + keccak(creation).hex() != hook["initCodeHash"] or predicted.lower() != hook["predictedAddress"].lower() or int(predicted, 16) & 16383 != 64:
                raise PlanError("Hook initcode/prediction/AFTER_SWAP flags mismatch")
        return target, "0x" + data.hex()

    def _call_args(self, typed: dict) -> list[Any]:
        if "requestRef" in typed and "planRef" in typed:
            return [_dotted(self.document, typed["requestRef"]), _dotted(self.document, typed["planRef"])]
        if "requestRef" in typed:
            return [_dotted(self.document, typed["requestRef"])]
        if "rowsRef" in typed:
            return [typed["epoch"], _dotted(self.document, typed["rowsRef"]), typed["minToken0Out"], typed["minToken1Out"]]
        return typed["args"]

    def build_transaction(self, stage_id: str) -> dict:
        self.validate_stages()
        stage = self.stage(stage_id)
        if stage["operation"] == "reveal":
            raise PlanError("private reveal requires descriptor-held salt input")
        if stage["operation"].startswith("deploy-"):
            target, data = self._deployment(stage)
        elif stage["operation"] == "swap":
            typed = stage["typedOperation"]
            if typed["recipient"] != stage["from"] or stage["from"] != self.document["roles"]["recipient"]:
                raise PlanError("swap recipient must be the original external execute caller")
            router = self.document["universalRouter"]
            if router["exactInputSingleType"] != EXACT_INPUT_SINGLE_TYPE or router["minHopPriceX36"] is not None or router["hookData"] != "0x" or router["commandV4Swap"] != "0x10" or router["actions"] != {"swapExactInSingle": "0x06", "settleAll": "0x0c", "takeAll": "0x0f"}:
                raise PlanError("Universal Router frozen encoding mismatch")
            data = encode_universal_router_swap(self.document["pool"], self.document["deployments"]["EnsembleHook"]["address"], typed)
            target = self.document["chain"]["canonical"]["UniversalRouter"]["address"]
        else:
            typed = stage["typedOperation"]
            address_to_name = {record["address"].lower(): name for name, record in self.document["deployments"].items()}
            name = address_to_name.get(stage["to"].lower())
            if name is None:
                canonical_name = next(
                    (label for label, record in self.document["chain"]["canonical"].items()
                     if record["address"].lower() == stage["to"].lower()),
                    None,
                )
                if canonical_name != "Permit2" or stage["operation"] != "permit2-approve-router":
                    raise PlanError("stage target is not a frozen deployment or typed Permit2 call")
                artifact = {"abi": []}
            else:
                artifact = self.artifacts[name]
            data = "0x" + artifact_support.encode_call(artifact, typed["signature"], self._call_args(typed)).hex()
            target = stage["to"]
        self._check_expected(stage, data)
        if target != stage["to"]:
            raise PlanError("stage target mismatch: " + stage_id)
        return {
            "chainId": CHAIN_ID, "stageId": stage_id, "from": stage["from"], "to": target,
            "nonce": int(stage["nonce"]), "value": 0, "data": data,
        }

    def public_transaction(self, stage_id: str) -> dict:
        stage = self.stage(stage_id)
        if stage["operation"] != "reveal":
            return self.build_transaction(stage_id)
        return {
            "chainId": CHAIN_ID, "stageId": stage_id, "from": stage["from"], "to": stage["to"],
            "nonce": int(stage["nonce"]), "value": 0, "expectedCalldata": dict(stage["expectedCalldata"]),
        }

    def build_private_reveal(self, stage_id: str, salt: str, *, expected: dict | None = None) -> str:
        self.validate_stages()
        stage = self.stage(stage_id)
        if stage["operation"] != "reveal":
            raise PlanError("private reveal requested for a public stage")
        typed = stage["typedOperation"]
        role = stage["senderRole"]
        forecast = self.document["lifecycle"]["forecastA" if role == "curatorA" else "forecastB"]
        if typed["qWad"] != forecast["qWad"] or typed["saltRef"] != forecast["saltRef"]:
            raise PlanError("reveal forecast/saltRef binding mismatch")
        salt_bytes = parse_hex(salt)
        if len(salt_bytes) != 32:
            raise PlanError("reveal salt must be 32 bytes")
        name = "EnsembleHook"
        data = "0x" + artifact_support.encode_call(self.artifacts[name], typed["signature"], [typed["qWad"], salt]).hex()
        raw = parse_hex(data)
        expected_record = expected if expected is not None else stage["expectedCalldata"]
        if hashlib.sha256(raw).hexdigest() != expected_record["sha256"] or "0x" + keccak(raw).hex() != expected_record["keccak256"]:
            raise PlanError("private reveal calldata hash mismatch")
        return data


def deployment_order(document: dict) -> list[str]:
    stages = document["stages"]
    seen = set()
    ordered = []
    for stage in stages:
        if any(dependency not in seen for dependency in stage["dependsOn"]):
            raise PlanError("stage dependencies are not topological")
        seen.add(stage["id"])
        if stage["operation"].startswith("deploy-"):
            ordered.append(stage["id"])
    return ordered


def compute_gas_fees(*, estimated_gas: int, base_fee: int, suggested_priority_fee: int, block_gas_limit: int, policies: dict) -> dict:
    values = (estimated_gas, base_fee, suggested_priority_fee, block_gas_limit)
    if any(isinstance(value, bool) or not isinstance(value, int) or value < 0 for value in values) or estimated_gas == 0 or block_gas_limit == 0:
        raise PlanError("invalid gas/fee input")
    priority = min(int(policies["absoluteMaxPriorityFeePerGasWei"]), _ceil_mul_div(suggested_priority_fee, policies["priorityFeeHeadroomBps"], 10000))
    max_fee = min(int(policies["absoluteMaxFeePerGasWei"]), _ceil_mul_div(base_fee, policies["baseFeeHeadroomBps"], 10000) + priority)
    gas_limit = _ceil_mul_div(estimated_gas, policies["gasLimitHeadroomBps"], 10000)
    if max_fee < base_fee + priority:
        raise PlanError("maxFee cap cannot cover pinned base fee plus priority fee")
    if gas_limit > int(policies["maxGasPerTransaction"]):
        raise PlanError("gas limit exceeds per-transaction cap")
    if gas_limit > block_gas_limit * policies["maxBlockGasShareBps"] // 10000:
        raise PlanError("gas limit exceeds pinned block gas share")
    return {
        "gasLimit": gas_limit, "priorityFeePerGas": priority, "maxFeePerGas": max_fee,
        "maxPriorityFeePerGas": priority, "worstCaseCostWei": gas_limit * max_fee,
    }


def require_role_budget(role: str, balance_wei: int, remaining_worst_case_wei: int, policies: dict) -> None:
    if min(balance_wei, remaining_worst_case_wei) < 0:
        raise PlanError("negative role budget")
    if role == "deployer":
        if remaining_worst_case_wei > int(policies["maxDeployerCostWei"]):
            raise PlanError("deployer remaining cost exceeds cap")
        required = remaining_worst_case_wei + int(policies["minDeployerRemainingWei"])
    elif role in ("curatorA", "curatorB"):
        if remaining_worst_case_wei > int(policies["maxCuratorCostWei"]):
            raise PlanError("curator all-in cost exceeds cap")
        required = remaining_worst_case_wei
    else:
        raise PlanError("unknown signer role")
    if balance_wei < required:
        raise PlanError("role balance is below exact remaining cost and reserve: " + role)


def validate_exit_oracle(oracle: dict) -> dict:
    if oracle["policy"] != "PRINCIPAL_PLUS_CASH_99_PERCENT_EXCLUDING_FEES_AND_DONATIONS":
        raise PlanError("exit payout oracle policy mismatch")
    for token in (0, 1):
        principal = parse_uint(oracle[f"reductionPrincipal{token}"])
        cash = parse_uint(oracle[f"cashClaimPay{token}"])
        expected = parse_uint(oracle[f"expectedPayout{token}"])
        minimum = parse_uint(oracle[f"minToken{token}Out"])
        if expected != principal + cash or minimum != expected * 99 // 100 or minimum == 0:
            raise PlanError("principal-plus-cash payout/min-out mismatch")
    return oracle


def validate_removal_oracle(oracle: dict) -> dict:
    if oracle["policy"] != "PRINCIPAL_99_PERCENT_EXCLUDING_FEES_AND_DONATIONS" or oracle["zeroLiquidity"] is not True:
        raise PlanError("removal oracle policy/zero-liquidity mismatch")
    for token in (0, 1):
        taken = parse_uint(oracle[f"taken{token}"])
        minimum = parse_uint(oracle[f"minToken{token}Out"])
        if minimum != taken * 99 // 100 or minimum == 0:
            raise PlanError("residual-position principal min-out mismatch")
    return oracle


def validate_observation(config: dict, receipt: dict) -> None:
    if config["observationDuration"] != 900 or config["fixedCloseCap"] < config["activationDeadline"] + 900:
        raise PlanError("manifest does not preserve the exact 900-second observation window")
    apply_timestamp = receipt["applyTimestamp"]
    started = receipt["observationStartedAt"]
    ended = receipt["observationEndsAt"]
    if apply_timestamp > config["activationDeadline"] or started != apply_timestamp:
        raise PlanError("apply/observation start relation mismatch")
    expected_end = min(apply_timestamp + 900, config["fixedCloseCap"])
    if ended != expected_end or ended - started != 900:
        raise PlanError("actual observation is not exactly 900 seconds")


CENTER_GRID_DOMAIN = keccak(text="ENSEMBLELP_HOOK3_K1_CENTER_GRID_V1")
FORECAST_DOMAIN = keccak(text="ENSEMBLELP_OCCUPANCY_V1")
POSITION_DOMAIN = keccak(abi_encode(["string"], ["ensemblelp.v0.position"]))
POSITION_TYPE = "(bytes32,int24,int24,uint128)[]"
DEPLOYER_ADDRESS = "0x503906a0743D146cb0202b7De09e1218bd05285d"
CURATOR_A_ADDRESS = "0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC"
CURATOR_B_ADDRESS = "0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F"
WAD = 10**18


def _hash32(value: bytes) -> str:
    return "0x" + keccak(value).hex()


def compute_pool_id(pool: dict, hook_address: str) -> str:
    key = (pool["currency0"], pool["currency1"], pool["fee"], pool["tickSpacing"], hook_address)
    return _hash32(abi_encode(["(address,address,uint24,int24,address)"], [key]))


def compute_grid_hash(document: dict) -> str:
    pool = document["pool"]
    config = document["lifecycle"]["config"]
    return _hash32(abi_encode(
        ["bytes32", "uint256", "bytes32", "int24", "int24", "int24"],
        [CENTER_GRID_DOMAIN, CHAIN_ID, parse_hex(pool["poolId"]), pool["openingTick"],
         config["tickSpacing"], config["centralHalfWidth"]],
    ))


def compute_roster_hash(document: dict) -> str:
    roles = document["roles"]
    return _hash32(abi_encode(
        ["address[2]", "uint256[2]"],
        [roles["curatorOrder"], [parse_uint(value) for value in roles["weights"]]],
    ))


def compute_position_salt(document: dict, index: int) -> str:
    if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index <= 4:
        raise PlanError("position index must be in 0..4")
    pool = document["pool"]
    return _hash32(abi_encode(
        ["bytes32", "uint256", "bytes32", "uint64", "bytes32", "address", "uint8"],
        [POSITION_DOMAIN, CHAIN_ID, parse_hex(pool["poolId"]), document["lifecycle"]["epoch"],
         parse_hex(pool["gridHash"]), document["deployments"]["EnsembleRouter"]["address"], index],
    ))


def compute_rows_hash(document: dict, rows: list[dict]) -> str:
    values = [
        (parse_hex(row["salt"]), row["lower"], row["upper"], parse_uint(row["liquidity"], maximum=2**128 - 1))
        for row in rows
    ]
    return _hash32(abi_encode(
        ["uint256", "bytes32", "address", POSITION_TYPE],
        [CHAIN_ID, parse_hex(document["pool"]["poolId"]),
         document["deployments"]["EnsembleRouter"]["address"], values],
    ))


def compute_q_hash(q_wad: list[str]) -> str:
    if len(q_wad) != 5:
        raise PlanError("forecast requires exactly five bins")
    return _hash32(abi_encode(["uint256[5]"], [[parse_uint(value) for value in q_wad]]))


def compute_commitment(document: dict, role: str, q_wad: list[str], salt: str) -> str:
    if role not in ("curatorA", "curatorB"):
        raise PlanError("unknown curator role")
    salt_bytes = parse_hex(salt)
    if len(salt_bytes) != 32:
        raise PlanError("commitment salt must be 32 bytes")
    pool = document["pool"]
    return _hash32(abi_encode(
        ["bytes32", "uint256", "address", "bytes32", "uint64", "int24", "bytes32", "bytes32", "address", "uint256[5]", "bytes32"],
        [FORECAST_DOMAIN, CHAIN_ID, document["deployments"]["EnsembleHook"]["address"],
         parse_hex(pool["poolId"]), document["lifecycle"]["epoch"], pool["openingTick"],
         parse_hex(pool["gridHash"]), parse_hex(pool["rosterHash"]), document["signers"][role]["address"],
         [parse_uint(value) for value in q_wad], salt_bytes],
    ))


def _validate_roles(document: dict) -> None:
    roles = document["roles"]
    signers = document["signers"]
    if signers["deployer"]["address"] != DEPLOYER_ADDRESS:
        raise PlanError("deployer role freeze mismatch")
    if signers["curatorA"]["address"] != CURATOR_A_ADDRESS or signers["curatorB"]["address"] != CURATOR_B_ADDRESS:
        raise PlanError("curator role freeze mismatch")
    for role in ("owner", "swapper", "depositor", "shareOwner", "recipient"):
        if roles[role] != DEPLOYER_ADDRESS:
            raise PlanError("deployer-derived role freeze mismatch: " + role)
    if roles["curatorOrder"] != [CURATOR_A_ADDRESS, CURATOR_B_ADDRESS]:
        raise PlanError("curator order freeze mismatch")
    if roles["weights"] != [str(WAD // 2), str(WAD // 2)] or sum(parse_uint(x) for x in roles["weights"]) != WAD:
        raise PlanError("curator weight freeze mismatch")
    if document["chain"]["chainId"] != CHAIN_ID or document["chain"]["name"] != "Ethereum Sepolia":
        raise PlanError("chain freeze mismatch")


def _validate_pool_and_lifecycle(document: dict, artifacts: dict[str, dict]) -> None:
    pool = document["pool"]
    lifecycle = document["lifecycle"]
    deployments = document["deployments"]
    token_addresses = sorted((deployments["TokenA"]["address"], deployments["TokenB"]["address"]), key=lambda value: int(value, 16))
    if [pool["currency0"], pool["currency1"]] != token_addresses or int(pool["currency0"], 16) >= int(pool["currency1"], 16):
        raise PlanError("token/currency numeric ordering mismatch")
    if compute_pool_id(pool, deployments["EnsembleHook"]["address"]) != pool["poolId"]:
        raise PlanError("PoolId mismatch")
    if compute_grid_hash(document) != pool["gridHash"] or compute_roster_hash(document) != pool["rosterHash"]:
        raise PlanError("grid/roster hash mismatch")
    config = lifecycle["config"]
    if config["fixedCloseCap"] != config["activationDeadline"] + 900:
        raise PlanError("frozen close cap must preserve exactly 900 seconds")
    for label in ("forecastA", "forecastB"):
        values = [parse_uint(value) for value in lifecycle[label]["qWad"]]
        if len(values) != 5 or min(values) < 10**12 or sum(values) != WAD:
            raise PlanError("forecast Q_MIN/WAD mismatch: " + label)
    aggregate = [str((int(a) + int(b)) // 2) for a, b in zip(lifecycle["forecastA"]["qWad"], lifecycle["forecastB"]["qWad"], strict=True)]
    if lifecycle["allocationRequest"]["qWad"] != aggregate:
        raise PlanError("equal-weight aggregate forecast mismatch")
    plan = lifecycle["allocationPlan"]
    if lifecycle["currentRows"] != [leg["position"] for leg in plan["legs"]]:
        raise PlanError("current rows are not the exact plan positions")
    for index, row in enumerate(lifecycle["currentRows"]):
        if row["salt"] != compute_position_salt(document, index):
            raise PlanError("position salt mismatch: " + str(index))
    if compute_rows_hash(document, lifecycle["currentRows"]) != lifecycle["currentRowsHash"]:
        raise PlanError("current rows hash mismatch")
    residual = lifecycle["partialExit"]["residualRows"]
    for before, after in zip(lifecycle["currentRows"], residual, strict=True):
        if any(before[key] != after[key] for key in ("salt", "lower", "upper")):
            raise PlanError("residual row identity mismatch")
        if parse_uint(after["liquidity"]) >= parse_uint(before["liquidity"]):
            raise PlanError("partial exit did not reduce residual liquidity")
    if compute_rows_hash(document, residual) != lifecycle["partialExit"]["residualRowsHash"]:
        raise PlanError("residual rows hash mismatch")
    removal = lifecycle["removeFiveRange"]
    if removal["rows"] != residual:
        raise PlanError("removal must use post-partial residual rows")
    validate_exit_oracle(lifecycle["partialExit"]["independentOracle"])
    validate_exit_oracle(lifecycle["fullExit"]["independentOracle"])
    validate_removal_oracle(removal["independentOracle"])
    for label in ("partialExit", "fullExit"):
        request = lifecycle[label]["request"]
        oracle = lifecycle[label]["independentOracle"]
        if request["minToken0Out"] != oracle["minToken0Out"] or request["minToken1Out"] != oracle["minToken1Out"]:
            raise PlanError("exit request/min-out oracle mismatch: " + label)
        if request["updateComparator"] is not False:
            raise PlanError("comparator update must be false")
    if lifecycle["partialExit"]["request"]["positions"] != lifecycle["currentRows"]:
        raise PlanError("partial exit must use current rows")
    full_request = lifecycle["fullExit"]["request"]
    if full_request["inventoryKind"] != 0 or full_request["positions"] or full_request["expectedInventoryHash"] != "0x" + "00" * 32:
        raise PlanError("full exit must be cash-only with empty inventory")
    if full_request["sharesBurned"] != full_request["expectedTotalSupply"] or lifecycle["fullExit"]["postState"]["totalSupply"] != "0":
        raise PlanError("full exit must burn all remaining shares")
    if removal["minToken0Out"] != removal["independentOracle"]["minToken0Out"] or removal["minToken1Out"] != removal["independentOracle"]["minToken1Out"]:
        raise PlanError("removal request/min-out oracle mismatch")
    if lifecycle["claims"] or lifecycle["obligations"] or lifecycle["openingReferenceTickPlaceholder"] != 0:
        raise PlanError("claims/obligations/opening placeholder freeze mismatch")
    router = artifacts["EnsembleRouter"]
    apply_stage = next(stage for stage in document["stages"] if stage["id"] == "S32.applyFiveRange")
    signature = apply_stage["typedOperation"]["signature"]
    matches = [item for item in router["abi"] if item.get("type") == "function" and item.get("name") == "applyFiveRangeAllocation"]
    if len(matches) != 1 or len(matches[0].get("inputs", [])) != 2:
        raise PlanError("canonical apply ABI is unavailable")
    request_item, plan_item = matches[0]["inputs"]
    if _hash32(artifact_support.encode_parameters([request_item], [lifecycle["allocationRequest"]])) != lifecycle["wholeRequestHash"]:
        raise PlanError("whole request hash mismatch")
    if _hash32(artifact_support.encode_parameters([plan_item], [plan])) != lifecycle["wholePlanHash"]:
        raise PlanError("whole plan hash mismatch")
    if signature != "applyFiveRangeAllocation(" + ",".join(artifact_support.canonical_type(item) for item in (request_item, plan_item)) + ")":
        raise PlanError("apply signature drift")


def validate_freeze(document: dict, artifacts: dict[str, dict]) -> dict:
    """Revalidate every offline role, domain, stage, and calldata binding."""
    if set(artifacts) != set(artifact_support.ARTIFACT_NAMES) or set(document["deployments"]) != set(artifacts):
        raise PlanError("exact 12-artifact/deployment set required")
    _validate_roles(document)
    _validate_pool_and_lifecycle(document, artifacts)
    planner = Planner(document, artifacts)
    stages = planner.validate_stages()
    for stage in stages:
        if stage["expectedCalldata"]["encoding"] == "hex":
            planner.build_transaction(stage["id"])
        else:
            public = planner.public_transaction(stage["id"])
            if "data" in public or "salt" in public:
                raise PlanError("private reveal material in public transaction")
    return {
        "chainId": CHAIN_ID,
        "artifacts": len(artifacts),
        "stages": len(stages),
        "publicCalldata": sum(stage["expectedCalldata"]["encoding"] == "hex" for stage in stages),
        "privateRevealHashes": sum(stage["expectedCalldata"]["encoding"] == "private-domain-hash" for stage in stages),
        "observationSeconds": document["lifecycle"]["config"]["observationDuration"],
    }
