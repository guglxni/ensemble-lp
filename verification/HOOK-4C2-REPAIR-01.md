# HOOK-4C2 repair 01 evidence

Status: repair implemented and locally verified. This is not a fresh independent specification or quality/security review. The coordinator must rebind the review manifest and obtain fresh reviews. Work is intentionally uncommitted.

## Repair

- `EnsembleEpochController.markAllocationApplied` now accepts a distinct nonzero `bytes32 allocationHash_` immediately before `startingTick_`. It retains `EmptyPositionSet` for a zero active-set hash, adds `EmptyAllocationHash` for a zero allocation hash, stores the two hashes separately in `EpochState`, and writes the planned-allocation hash to `PolicyRecord.allocationHash`. The existing `ALLOCATION_APPLIED` event remains active-set-only and unchanged.
- Five-range application passes its existing full `FIVE_RANGE_EVIDENCE_DOMAIN` evidence hash as `allocationHash_`; the narrower ordered-position commitment remains `activePositionSetHash`.
- Center application computes `keccak256(abi.encode(DIRECT_POSITION_ALLOCATION_EVIDENCE_DOMAIN, block.chainid, address(this), hook, manager, operation))` over the complete `DirectPositionOperation`. The new domain constant is `keccak256("ENSEMBLELP_DIRECT_POSITION_ALLOCATION_EVIDENCE_V1")` in `AllocationExecutionTypes.sol`.
- The delegatecall comment now states that `address(this)` remains the router, while `msg.sender` remains the original external caller and is unused by the view proofs.
- Existing tests were strengthened without adding, deleting, or renaming test identities: distinct state/policy allocation-hash assertions and zero-allocation rejection in `EpochLifecycle`; full five-range evidence assertions plus a same-set/different-source control; independent center full-operation hashing plus a different-limit/same-set control.

## TDD evidence

Scratch root: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4c2-repair-01/`.

All five owned pre-edit source/test files were copied to `preedit/` before any edit. Source and backup SHA-256 readbacks matched 5/5 and are recorded in `preedit-sha256.json`.

### Behavioral RED before production edits

Command from `protocol/`:

```text
forge test -vvv --match-test 'test_(centerApplicationAlsoWritesStateAndPolicyAllocationHash|applyMintsFiveRealPositionsSettlesOnceAndStoresEvidence)'
```

Exit 1; 0 passed, 2 failed (`red-integration.log`). Both tests compiled and executed the real allocation paths before failing on the conflated stored hash:

```text
[FAIL: assertion failed: 0x6a6d715d19557a6599bb04d5142dfa13228b4080a786ce7213db14879ac7dd81 != 0x2086425b7df136d6d553accceb7cfbe942484b77c964a7c34247f7917a6984b3] test_applyMintsFiveRealPositionsSettlesOnceAndStoresEvidence()
[FAIL: assertion failed: 0xb8ed3a3fae8c6d7c0449bda11e996b878973748dde45e5443c05f1511b3a69f8 != 0x9f4a5967d87d22b5b4a156e306c2d06fcdbf8ecbb7a6b680c009629a96e58da4] test_centerApplicationAlsoWritesStateAndPolicyAllocationHash()
```

The first value in each failure was the incorrectly stored active-set hash; the second was the required full evidence/operation hash. `EpochLifecycle` was strengthened with the intentional ABI update after this integration RED. No missing-signature compile error was counted as behavioral RED.

### GREEN and final gates

- Focused integration pair: 2/2 passed (`green-integration.log`).
- `EpochLifecycle`: 32/32 passed (`green-epoch-lifecycle.log`).
- Final five-range file, including mixed decimals: 12/12 passed (`green-five-range-final.log`).
- Final center control: 1/1 passed (`green-center-final.log`).
- From `protocol/`, `forge test -vvv`: exit 0; **154 passed, 0 failed, 0 skipped** (`full-forge-final.log`).
- From repository root, `python -m unittest tools.tests.test_math_fixture -v`: exit 0; **18/18 passed** (`python-fixture.log`).
- From `protocol/`, `forge fmt --check`: exit 0 (`fmt-check-final.log`).
- From `protocol/`, `forge build --force --sizes`: exit 0 (`build-sizes-final.log`). Nine pre-existing `AllocationMath.t.sol` mutability warnings and existing lint notes remain; this is not a warning-free build.

Programmatic final verification parsed exactly **154 unique Success identities**, identical to the revision-1 manifest set, with none missing, unexpected, or duplicated. All **15/15 accepted HOOK-4C1 manifest files remain byte-exact**. No unexpected HOOK-4C2 manifest-tracked file changed; only the four owned files present in that manifest differ. Results and hashes are in `final-verification.json`.

## Source/test hash changes

| File | Before SHA-256 | After SHA-256 |
|---|---|---|
| `protocol/src/EnsembleEpochController.sol` | `802d08d4494084443ccb0ec1f6126fbf9c6a453a18a0d2fb1c3d196287036af9` | `3d81f57917af1584896152e5936adcbe264c4dd9c37995904dde3da559ba22de` |
| `protocol/src/EnsembleRouter.sol` | `3692b38733e5e3ff85c5c92f25ce1a27089641d3850c75e9833a6e02ad5caedc` | `194e46d06ed8fcf3339ff136cef7cae5370a18f45039828d17e155f5abed4754` |
| `protocol/src/types/AllocationExecutionTypes.sol` | `3804f5f4a1bfb1e8376957061a02720c237df7959690094959cfdb95cd612cef` | `747dd87afb504826c630baa592581169d76e42f1d618d3c328df99b5b265a1b3` |
| `protocol/test/unit/EpochLifecycle.t.sol` | `fabf17b2294b01775f8691865f079618b39c87fe8b0ac0da0126440b1ca0f491` | `4e1f1b0a71a48253ae3b7b53ce1582425fe0f4e1a548ed1c6ae25b6ee4d935af` |
| `protocol/test/integration/FiveRangeAllocationLifecycle.t.sol` | `26f1f3048aefe553904fe513c31c3d43733a6adff9a2a9cd355cb7b7a88e58dc` | `5dad1f4d26bbffc66ae22f0675901a1af29394496c4d5eb1f24709593e747b19` |

In particular, the accepted `AllocationMath.sol`, `EnsembleTypes.sol`, and `AllocationMath.t.sol` hashes remain respectively:

```text
2ed5100485c8a7e4d8a0634db29a95c4b42cb1d961cbae3135c32a61860b52e7
f4e8c2d4f3b4d242527a3e73bc30976fb49623510a865872de7fba13289ec9d2
e603f85a887eb9d9166039b33cb5ceda55eec2e0e7fe00f6bb882f39674b28b7
```

## Runtime sizes and fixture gas

| Contract | Before runtime B | After runtime B | Delta B | EIP-170 margin B |
|---|---:|---:|---:|---:|
| EnsembleEpochController | 11,325 | 11,351 | +26 | 13,225 |
| EnsembleHook | 23,954 | 23,980 | +26 | 596 |
| EnsembleRouter | 21,010 | 21,116 | +106 | 3,460 |
| FiveRangeAllocationExecution | 14,172 | 14,172 | 0 | 10,404 |

All runtime margins remain positive. The hook source was not edited; its inherited controller/runtime changed by 26 bytes.

| Fixture measurement | Before gas | After gas | Delta gas |
|---|---:|---:|---:|
| K=5 apply | 1,279,282 | 1,279,057 | -225 |
| K=5 full remove | 287,710 | 287,721 | +11 |

Gas values are fixture-specific `gasleft()` measurements, not worst-case bounds.

## Scope and limitations

- Only the five authorized existing source/test files were edited; this receipt is the sole new repository file. No hook source, accepted math/types, other tests, configuration, documentation, dependencies, or review manifest was edited.
- No Git, network, RPC, deployment, credential, publication, or submission operation was performed.
- This remains local pinned-PoolManager integration evidence only. It is not a deployment, production-security, economic-return, worst-case-gas, vault, publication, submission, or submission-readiness claim.
- Existing limitations remain: marks are owner-supplied freshness-checked evidence rather than an authenticated oracle; Router still requires zero reserves until a real obligation ledger exists.
