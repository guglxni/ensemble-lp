# Reproduce EnsembleLP locally

This guide reproduces local arithmetic, contract tests and owned-chain evidence. It does not deploy to a public chain or turn retained evidence into production approval.

Current review boundary:

- Protocol implementation: accepted through `verification/HOOK-5B-ACCEPTANCE.md`.
- Core owned-Anvil demo: approved by `verification/HOOK-6-DEMO-REVIEW-04.md`.
- Integrated Vault/direct-exit demo: real K0/K1/K5 run/replay and mutation records exist; **final integrated-demo review is in progress**.
- External state: no testnet/mainnet deployment, external RPC evidence, public release, organizer contact or submission.

## 1. Recorded toolchain

| Component | Selected or recorded version |
|---|---|
| Foundry (`forge`, `anvil`, `cast`) | `1.5.0-stable` |
| Foundry tool commit | `1c57854462289b2e71ee7654cd6666217ed86ffd` |
| Solc | `0.8.26` |
| EVM | Cancun |
| Solidity compilation | via-IR, optimizer enabled, 200 runs, `ffi = false` |
| `Uniswap/v4-core` | `bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6` |
| `foundry-rs/forge-std` | `15b2df92a05d4d2f76a06653872fefb287e0e01c` |
| Python used by retained integrated evidence | `3.12.6` |
| Node / npm recorded for this setup | `26.7.0` / `11.19.0` |

The demo runners require Python 3.10+ standard library. The backend has a separate fully resolved lock in `backend/requirements.lock.txt`; frontend packages are locked by `frontend/package-lock.json`.

Check the local tools:

```bash
forge --version
anvil --version
cast --version
python3 --version
node --version
npm --version
```

A version printout is environment evidence only. It is not a passing build or test.

## 2. Bootstrap exact protocol dependencies

Run from the repository root. The commands require authenticated `gh` for first-time public-source retrieval. Later Forge commands use `--offline` and need the selected Solc already available.

```bash
cd protocol
mkdir -p lib

V4_SHA=bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6
test ! -e lib/v4-core
test "$(gh api "repos/Uniswap/v4-core/commits/$V4_SHA" --jq .sha)" = "$V4_SHA"
gh repo clone Uniswap/v4-core lib/v4-core
git -C lib/v4-core checkout --detach "$V4_SHA"
git -C lib/v4-core submodule update --init --recursive
test "$(git -C lib/v4-core rev-parse HEAD)" = "$V4_SHA"
test -z "$(git -C lib/v4-core status --short)"

FORGE_STD_SHA=15b2df92a05d4d2f76a06653872fefb287e0e01c
test ! -e lib/forge-std
test "$(gh api "repos/foundry-rs/forge-std/commits/$FORGE_STD_SHA" --jq .sha)" = "$FORGE_STD_SHA"
gh repo clone foundry-rs/forge-std lib/forge-std
git -C lib/forge-std checkout --detach "$FORGE_STD_SHA"
git -C lib/forge-std submodule update --init --recursive
test "$(git -C lib/forge-std rev-parse HEAD)" = "$FORGE_STD_SHA"
test -z "$(git -C lib/forge-std status --short)"

git -C lib/v4-core submodule status --recursive
```

Do not replace a full SHA with a branch, move a pin to make a build pass, or copy nested checkouts into root Git. `protocol/lib/` is ignored intentionally. The recursive pins and license boundaries are in `protocol/dependencies.lock.json` and `protocol/NOTICE.md`.

The lock's `project_root_git` field predates the curated root Git initialization; the dependency revisions remain the selected pins.

## 3. Install the synthetic UI and API

From the repository root:

```bash
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.lock.txt
backend/.venv/bin/python -m pip check
npm --prefix frontend ci
```

Run the API:

```bash
backend/.venv/bin/uvicorn backend.ensemblelp.api:app --host 127.0.0.1 --port 8000
```

Run Vite in a second terminal:

```bash
npm --prefix frontend run dev
```

Vite proxies `/api` to `127.0.0.1:8000`. The interface is synthetic/local only. It does not read the chain, sign transactions or measure LP economics.

## 4. Run test layers separately

Python helpers, core-demo regressions and integrated-runner regressions from the repository root:

```bash
python3 -m unittest discover -s tools/tests -v
python3 -m unittest tools.demo.test_local_demo -v
python3 -m unittest tools.vault_demo.test_local_vault_demo -v
```

Backend and frontend:

```bash
backend/.venv/bin/python -m pytest backend/tests -q
npm --prefix frontend run test -- --run
npm --prefix frontend run typecheck
npm --prefix frontend run build
```

Forge from `protocol/`, in separate invocations:

```bash
cd protocol
forge test --json --offline
forge fmt --check
forge build --force --sizes --offline
```

Do not treat a root-level command that prints `Nothing to compile` as a Solidity run. Preserve each command's actual exit code and parse the named test identities. A later successful logging command must not hide an earlier failure.

The retained integrated candidate record contains 288 Forge, 77 helper, 17 core-demo and 61 Vault-demo Python tests. Those are recorded counts, not a claim that this guide was executed during repository setup.

## 5. Verify retained evidence offline

Core demo, from the repository root:

```bash
python3 tools/demo/local_demo.py verify
```

Integrated original and fresh evidence:

```bash
python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault/evidence.json
python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault-replay/evidence.json
```

These commands do not start Anvil. They check internal consistency, source/artifact hashes, raw/decoded agreement and accounting. Offline verification does not authenticate an arbitrary uncrossreferenced chain history.

Useful retained files:

| Path | Role |
|---|---|
| `demo/local/evidence.json` | Approved core-demo raw run and decoded evidence |
| `demo/local/replay-report.json` | Core fresh-replay comparison |
| `demo/local/artifacts/` | Exact 12 core-demo Forge artifacts |
| `demo/vault/evidence.json` | Integrated K0/K1/K5 candidate run |
| `demo/vault/final-verification-summary.json` | Integrated execution summary |
| `demo/vault/mutation-report.json` | Retained report: 14,708 executed cases. Manifest 06 binds a different hash. See [VAULT-MUTATION-EVIDENCE.md](VAULT-MUTATION-EVIDENCE.md) |
| `demo/vault/artifacts/` | Exact 16 integrated run artifacts |
| `demo/vault-replay/evidence.json` | Separate fresh-chain integrated run |
| `demo/vault-replay/replay-report.json` | Integrated raw/semantic replay comparison |
| `demo/vault-replay/artifacts/` | Artifacts captured beside the fresh evidence |

## 6. Generate a fresh integrated run and replay

The integrated runner rejects preexisting output targets and requires non-overlapping input/output trees. Do not delete or overwrite the retained candidate evidence to make the canonical commands rerun. Use a fresh scratch root:

```bash
WORK="$(mktemp -d "${TMPDIR:-/tmp}/ensemblelp-vault.XXXXXX")"

python3 tools/vault_demo/local_vault_demo.py run \
  --evidence "$WORK/vault/evidence.json"
python3 tools/vault_demo/local_vault_demo.py verify \
  --evidence "$WORK/vault/evidence.json"
python3 tools/vault_demo/local_vault_demo.py replay \
  --evidence "$WORK/vault/evidence.json" \
  --fresh-evidence "$WORK/vault-replay/evidence.json"
python3 tools/vault_demo/local_vault_demo.py verify \
  --evidence "$WORK/vault-replay/evidence.json"
```

`run` and `replay` each start a newly owned loopback Anvil process group. They use unlocked local test accounts, deploy the real contracts and pinned PoolManager, invoke offline Forge stages, capture raw receipts/readbacks/runtime code, and clean up owned processes. There is no RPC URL option and no credential input.

The retained canonical locations remain `demo/vault/` and `demo/vault-replay/`. A scratch run is fresh reproduction evidence, not a replacement for the reviewed candidate bytes.

For the core lifecycle runner, the canonical commands from the repository root are:

```bash
python3 tools/demo/local_demo.py run
python3 tools/demo/local_demo.py verify
python3 tools/demo/local_demo.py replay
```

The core demo does not execute Vault deposits or exits. `run` regenerates the canonical core evidence; archive the existing directory first if the exact reviewed bytes must be preserved.

## 7. Mutation controls

The integrated mutation driver derives cases from the actual evidence and artifact graph. It uses the public `verify` and `replay` commands, retains unchanged and coordinated raw/decoded controls, and requires every generated case to execute without skips.

Run it against a fresh scratch copy, not the retained report:

```bash
python3 tools/vault_demo/local_vault_demo.py mutate \
  --evidence "$WORK/vault/evidence.json"
```

`--jobs N` parallelizes eligible offline CLI cases only. Owned-chain controls remain sequential. The retained `demo/vault/mutation-report.json` has 14,708 generated and executed cases, zero skipped, across 190 categories, and SHA-256 `660f27da8e9fb24d200dc5f41fea66d26d058a5f1158cd55f6af0d9066fbddaf`. Manifest 06 still binds `9ac1027ad2e8aa7226af082ea6835c1b1e46b352ce1f4014cdf1e9cc0205125a`. See [VAULT-MUTATION-EVIDENCE.md](VAULT-MUTATION-EVIDENCE.md). This file is the retained record, not a target for a changed tree and not independent acceptance.

## 8. Artifact and evidence inclusion policy

Root Git tracks source, specifications, reviews and replay-required evidence. It intentionally excludes:

- `.env`, credentials, private keys, keystores and signing material;
- `node_modules`, virtual environments, caches and transient test state;
- `protocol/out`, `protocol/cache` and `protocol/broadcast` build output;
- `protocol/lib` and nested research reference checkouts, preventing accidental gitlinks;
- raw research primary texts, API captures, competitor page dumps and private/raw directories;
- `verification/gitleaks.json` and other raw scanner output.

The generic `artifacts/` ignore has explicit exceptions for:

```text
demo/local/artifacts/
demo/vault/artifacts/
demo/vault-replay/artifacts/
```

The core demo's `demo/local/broadcast/` is also retained because replay authenticates those exact stage files. Do not broadly unignore build directories. Do not edit evidence, hashes or review manifests to reconcile a changed implementation; regenerate through the real runner and repeat review.

## 9. Review and signing policy

Behavior changes follow this order:

1. Identify the binding requirement, units, caller and failure semantics.
2. Add a focused failing test at the real public behavior.
3. Make the smallest implementation change and run affected neighbors.
4. Run the relevant real pinned-v4 integration and negative controls.
5. Obtain independent specification review, then quality/security review, on exact file hashes.
6. Re-run integrated gates after writers quiesce and record any remaining scope.

A component pass does not transfer to changed bytes. A local demo pass is not production security, oracle authenticity, target-chain gas, economic improvement or submission eligibility.

Commits must use the contributor's existing signing configuration. Do not disable signing, use an unsigned override, print a private key, or request a key passphrase. If the signing key is locked or unavailable, leave the work uncommitted and report the blocker. Public visibility, external publication, organizer contact, testnet/mainnet transactions and submission each require separate explicit authorization.
