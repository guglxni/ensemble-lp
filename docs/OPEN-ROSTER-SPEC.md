# Open roster (judge demo)

Live addresses, explorers, and the Demo Day windows are in [JUDGE-EPOCH.md](JUDGE-EPOCH.md) and `deployments/judge-demo.json`.

Testnet demo of the EnsembleLP epoch, with one product change: any wallet may submit one forecast during the commit window. v1 sources under `protocol/src/*.sol` are not modified. New code is `protocol/src/open/`. The public swap router is `protocol/src/periphery/EnsemblePublicSwapRouter.sol`.

This build is unaudited. Tokens are permissionless mintable mocks. Nothing here is production liquidity.

## What stayed the same

- Five bins, probabilities in WAD (`1e18`), each bin at least `Q_MIN_WAD` (`1e12`), sum exactly `1e18`.
- Commit/reveal preimage is `ForecastValidation.commitment` (`ENSEMBLELP_OCCUPANCY_V1`).
- Weighted linear pool and largest-remainder normalization. For two forecasts the pool matches `ForecastValidation.aggregate`.
- Row liquidity `L_i = floor(LProbe_i * lambdaWad * qWad_i / 1e36)`, at most five positions, via `AllocationMath.liquidityForLambda`.
- Relative log score and the ordered cumulative Hedge update. For two priors the update matches `FixedPointScoring.updatedWeights`.
- Phases `IDLE / COMMIT / REVEAL / ACTIVE / CLOSING / FINALIZED`.
- The hook permission is `AFTER_SWAP` only. `afterSwap` returns a zero delta. It does not take tokens.
- `requestClose` and `finalizeManual` are permissionless once their windows are open.
- `expireAllocation` is permissionless after the activation deadline when the cohort is locked and no plan was applied.

## What changed

- There is no constructor roster and no pair of curator addresses.
- `commit` and `reveal` use `msg.sender`. One commitment per address per epoch.
- The cohort cap is 32 (`cohortCap()`).
- There is no commit bond. Filling the 32 slots with junk commitments is an accepted testnet grief. A filled cohort cannot be expanded, and those addresses can refuse to reveal.
- The roster hash inside the commitment is not the v1 two-address hash. It is fixed when the epoch opens, so a visitor can commit before knowing who else will join:

```text
keccak256(abi.encode(
    keccak256("ENSEMBLELP_OPEN_ROSTER_V1"),
    chainId,
    hook,
    poolId,
    epoch,          // uint256 in the ABI word, value is the uint64 epoch
    uint256(32)
))
```

- A first-time forecaster's raw prior is `1e18`. A returner's raw prior is their stored influence. If both are present, each newcomer is given the mean stored weight of the returners in that lock, then all raw priors are normalized onto `1e18`. One valid reveal does not move stored influence. Two or more do, through the Hedge update.
- The owner (the testnet deployer) may `abortEpoch()` from `COMMIT` or `REVEAL` before observation starts. That is a recovery hatch so a stuck rehearsal cannot brick the hook. It cannot abort `ACTIVE`.

## Window caps

| Field | Maximum |
| --- | --- |
| `commitDuration` | 30 days |
| `revealDuration` | 30 days |
| `observationDuration` | 30 days |
| `callbackGracePeriod` | 7 days |

Ordering is the v1 rule: `commitDeadline < revealDeadline < activationDeadline <= fixedCloseCap`, all of those deadlines strict except the last comparison. `fixedCloseCap` and `activationDeadline` are absolute timestamps. Observation ends at `min(start + observationDuration, fixedCloseCap)`.

The judge epochs use the same absolute UTC deadlines on every lane. Durations are whatever remains from the block timestamp at `openEpoch`, so they differ by a few seconds across chains and still land on these timestamps:

| Boundary | UTC |
| --- | --- |
| Commit deadline | 2026-12-11 16:00:00 |
| Reveal deadline | 2026-12-11 20:00:00 |
| Activation deadline | 2026-12-11 22:00:00 |
| Close cap | 2026-12-12 06:00:00 |
| Observation length | 10 hours, clipped by the close cap |
| Grace after observation end | 120 seconds |

A judge can commit through 16:00 UTC on Demo Day, reveal until 20:00 UTC, and the deployer can place the five positions until 22:00 UTC. Swaps that count toward occupancy happen only in `ACTIVE`, after that placement.

## Commit and reveal

```text
commitment = keccak256(abi.encode(
    keccak256("ENSEMBLELP_OCCUPANCY_V1"),
    chainId,
    hook,
    poolId,
    epoch,
    openingReferenceTick,   // int24
    gridHash,
    rosterHash,             // rosterHashFor(epoch) above
    forecaster,             // msg.sender
    qWad,                   // uint256[5]
    salt
))
```

`hook.forecastCommitment(...)` computes that hash. The salt is public once `reveal` is called. This is ordering, not confidentiality.

Call sequence for a visitor:

1. `commit(bytes32)` during `COMMIT`, before `commitDeadline`.
2. Anyone calls `beginReveal()` at or after `commitDeadline`.
3. `reveal(uint256[5] qWad, bytes32 salt)` during `REVEAL`, before `revealDeadline`. The bins must match the commitment and the WAD rules.
4. Anyone calls `lockCohort()` at or after `revealDeadline`.
5. The owner calls `EnsembleOpenActivator.activate(probes, lambdaWad, maxToken0, maxToken1)` before `activationDeadline`. That places five positions and moves the hook to `ACTIVE`.
6. Swap with `EnsemblePublicSwapRouter.swapExactInput` against `hook.poolKey()`. The caller must approve the router for the input token. `mint(address,uint256)` on either mock token is public.
7. Anyone calls `requestClose()` at or after `observationEndsAt`, then `finalizeManual()` after `observationEndsAt + callbackGracePeriod`.

`afterSwap` records the pool tick. The `sender` argument is the router, not the trader. It is not an authorization check. Swaps outside `ACTIVE` revert, except `CLOSING` and `FINALIZED` after observation has started, which return without counting.

## Contracts

| Contract | Role |
| --- | --- |
| `EnsembleOpenHook` | Pool hook and epoch machine. Address must carry only the `AFTER_SWAP` flag (`uint160(hook) & 0x3fff == 0x40`). |
| `EnsembleOpenScoring` | External linear pool, score, and Hedge update. |
| `EnsembleOpenActivator` | The hook's `router`. Owner places or removes the five positions. |
| `EnsemblePublicSwapRouter` | Stateless exact-input swap router for visitors. |

ABIs: `protocol/abi/open/`.

## Lanes

The same hook system is deployed separately on Ethereum Sepolia (11155111), Base Sepolia (84532), and Unichain Sepolia (1301), each against that chain's canonical Uniswap v4 PoolManager. Addresses, pool ids, transaction hashes, and the judge-epoch config hash live in `deployments/<lane>/open-roster/deployment.json` (`schema` `ensemblelp-open-roster/v1`). The single cross-chain file is `deployments/judge-demo.json`.

Reactive callback proxies were read back on 2026-12-04. All three have 218 bytes of identical code (`sha256` `f5938b3271bd8a450c33e7f0a0930da35e0cb7a1b00183ebd81bf4a0438a13b3`):

| Chain | Callback proxy |
| --- | --- |
| Ethereum Sepolia | `0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4` |
| Base Sepolia | `0x476F44b11F5C942c58f4c8E3d0300E5710743585` |
| Unichain Sepolia | `0x775c9B990ADe401060B78D0e98684eEf8d2466C1` |

This deployment does not deploy a Reactive keeper. The keeper worker subscribes with the hook, pool id, epoch, config hash, and callback proxy in the deployment json.

## Threat review

- **Cohort griefing.** No bond and a hard cap of 32. An attacker can occupy every seat with commitments they never reveal. Accepted for this testnet demo. `abortEpoch` lets the owner discard a `COMMIT` or `REVEAL` epoch that has not started observation.
- **Commit/reveal binding.** The hash binds chain, hook, pool, epoch, opening tick, grid, the open-roster domain, the caller, the five bins, and the salt. It does not bind the rest of the cohort, because that set is unknown while the commit window is open. Reveal checks the caller, the phase, the deadline, the hash, and the bin rules. A commitment cannot be revealed by a different address.
- **Hook permissions.** Only `AFTER_SWAP`. The constructor checks the address flags. The callback checks `msg.sender == PoolManager` and the pool id, then returns selector plus a zero delta. There is no `beforeSwapReturnDelta` and no token pull inside the hook.
- **Reentrancy.** `commit` and `reveal` do not call out. `lockCohort` and scoring call the immutable scoring contract, which is pure. `afterSwap` only reads pool state. The activator sets a lock, binds the unlock payload to a hash, and accepts the callback only from the PoolManager.
- **v1 sources.** No file under the existing `protocol/src` tree was edited. The open contracts call the existing libraries. Reviews that bind v1 bytecode hashes are unchanged.
- **Owner.** The deployer opens epochs, aborts a pre-observation epoch, activates liquidity, and removes it. Close and finalize stay permissionless. The hook is not upgradeable.
- **Tokens and routers.** Mock ERC-20s with public `mint`. The public router rejects fee-on-transfer tokens, native currency, and reentrant callbacks. The demo is not an audit and not mainnet.
