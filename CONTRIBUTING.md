# Contributing to EnsembleLP

EnsembleLP is a local protocol implementation with a synthetic forecast studio and replayable owned-chain demos. Contributions must preserve the difference between forecast calibration, actual v4 execution, Vault accounting and economic performance.

Current acceptance boundary:

- Protocol source is accepted through `verification/HOOK-5B-ACCEPTANCE.md`.
- The core demo is approved by `verification/HOOK-6-DEMO-REVIEW-04.md`.
- The integrated Vault/direct-exit demo has candidate evidence; **final integrated-demo review is in progress**.
- No testnet/mainnet deployment, production security approval, public release or submission is implied.

## Read before editing

Start with the documents that own the behavior you intend to change:

1. `PRD.md` and `REQUIREMENTS.md` for user and acceptance requirements.
2. `ARCHITECTURE.md`, `MATH.md`, `docs/CONTRACTS.md` and `docs/ALLOCATION.md` for state, units and algorithms.
3. `SECURITY.md` and `TESTING.md` for authorization, failure and evidence controls.
4. `docs/RESEARCH-FOUNDATIONS.md` for source-to-implementation mapping.
5. `docs/REPRODUCE.md` for exact tool pins, commands and artifact policy.
6. The newest applicable review manifest before touching a reviewed file.

Do not edit a binding specification to match an implementation bug. Raise the conflict and obtain a reviewed design decision.

## Development workflow

1. **Name the behavior.** Identify the actor, public entrypoint, input units, state transition, events and failure modes.
2. **Write the failing test.** Exercise the real public behavior, not only a helper. Keep a meaningful RED record.
3. **Make the smallest change.** Preserve the five-bin order, domain binding, missing-data semantics, exact token accounting and atomic rollback.
4. **Run adjacent controls.** Include wrong caller, wrong pool/epoch, stale or missing data, duplicate action, rounding boundary and valid retry where relevant.
5. **Run integrated gates.** Use the commands in `docs/REPRODUCE.md`; Forge commands run separately from `protocol/`.
6. **Request independent review.** Specification review comes before quality/security review. Both must cover the exact resulting hashes and caller/consumer behavior.
7. **Re-run after integration.** A component approval does not transfer to changed bytes or a later combined tree.

Do not report a documentation audit as a contract test, a mock as pinned-v4 integration, a local Anvil run as testnet deployment, or a forecast score as LP return.

## Non-negotiable protocol invariants

- Forecasts contain exactly five positive WAD probabilities in `far-below`, `below`, `center`, `above`, `far-above` order.
- Commitments bind chain, hook, pool, epoch, grid, roster, curator, forecast and salt. Reveal validation occurs before aggregation.
- Missing or invalid reveals remain unavailable. Do not zero-fill, extrapolate or silently renormalize persistent missing-member weights.
- Observation starts only after a valid cohort and successful allocation. Elapsed time belongs to the previous tick's exact half-open bin.
- Close flushes once to the exclusive observation end. Incomplete observation cannot produce a scored epoch.
- Allocation uses the pinned v4 amount path, exact token decimals, net balances, explicit reserves and deterministic integer fitting. Any invalid positive row or mismatched plan fails before mutation.
- Router-owned position identity includes owner, lower tick, upper tick and salt. Active-position-set and allocation-evidence hashes remain distinct.
- Actual inventory, claims, obligations, actual shares, synthetic benchmark shares and diagnostic marks remain separate units.
- Later deposits use one full-precision proportional division. Technical exit is not gated by a forecast, score, oracle or callback, but unsupported inventory and reconciliation failures roll back atomically.
- Full exit cannot burn the last shares while a supported asset, live position or obligation remains omitted or unsettled.

## Tests and evidence

From the repository root:

```bash
python3 -m unittest discover -s tools/tests -v
python3 -m unittest tools.demo.test_local_demo -v
python3 -m unittest tools.vault_demo.test_local_vault_demo -v
backend/.venv/bin/python -m pytest backend/tests -q
npm --prefix frontend run test -- --run
npm --prefix frontend run typecheck
npm --prefix frontend run build
```

From `protocol/`:

```bash
forge test --json --offline
forge fmt --check
forge build --force --sizes --offline
```

Record the actual command, working directory, runtime, exit code, named test count and relevant source hashes. Zero discovered tests, unexpected skips, swallowed parser errors and copied historical passes are failures.

For demo changes, retain raw receipts, logs, readbacks, runtime code and exact artifacts. Offline `verify` is internal consistency; fresh owned-chain `replay` authenticates raw chain data. Keep original and fresh evidence in non-overlapping trees. Never edit evidence or a manifest to make a changed tree appear reviewed.

## Frontend and synthetic data

The React interface is a synthetic/local forecast studio. Keep the `SYNTHETIC / LOCAL ONLY` label visible. A target probability is not a token amount, liquidity quantity, TVL, fee, APY or profit figure. Stale input, failed requests, unavailable execution and unavailable economics need explicit text, not color alone.

Do not wire the UI to a wallet, external RPC, API credential or chain without a separate reviewed task and explicit authorization.

## Secrets and dependency hygiene

Never commit or paste:

- private keys, mnemonics, passphrases, keystores or signing material;
- `.env` values, API tokens, RPC credentials or session tokens;
- raw secret-scan reports containing candidate matches;
- unrelated nested dependency checkouts or accidental gitlinks.

Use `backend/requirements.lock.txt`, `frontend/package-lock.json` and `protocol/dependencies.lock.json`. Resolve and verify exact full commits before cloning protocol dependencies. Do not silently upgrade a pin or infer a license from repository reachability.

Run secret scanning before committing a curated tree. Keep raw reports in excluded scratch and classify candidates without printing their values. Unresolved sensitive content blocks the commit and push.

## Commits and pull requests

Commits must remain signed with the existing user configuration and key. Do not disable signing, bypass a locked key or request its passphrase. If signing is unavailable, leave the work uncommitted and report the exact blocker.

A pull request should include:

- the behavior and requirement changed;
- exact tests run and their results;
- evidence level and remaining gates;
- any dependency, license or API boundary affected;
- before/after hashes for reviewed evidence where applicable.

Do not add CI badges or workflows for checks that have not run. Public visibility, external publication, organizer contact, testnet/mainnet actions and submission require separate explicit approval.

## License

The root project license is **unselected**. Do not add a license badge, license file or open-source claim without a separate user decision. Dependencies retain their own notices; see `protocol/NOTICE.md`.
