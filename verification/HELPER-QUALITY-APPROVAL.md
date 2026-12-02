# Independent helper quality verdict

**Verdict: REQUEST_CHANGES — four documentation/synthetic helpers in the bound snapshot only.** The prior three Important defects are closed and the frozen-source identity, all 45 named baseline tests, six additions, canonical fixture, and primary public controls verify. One Important contract defect remains: the bounded update can silently erase a valid positive roster weight during WAD rounding. One Minor robustness defect was also reproduced: a malformed Markdown URL raises uncaught `ValueError` and prevents structured CLI output. This is not a product, economics, on-chain, source-truth, or general security approval.

## Bound input and runtime

Checked the four helper/test file hashes against the frozen manifest `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-helper-quality-v3-manifest.json`; the protected fixture hash is also included. The final hash check after test/probe execution matched every expected byte hash:

| File | SHA-256 |
|---|---|
| `tools/audit_docs.py` | `467b3bb3a085289fb1aaa7b8e9aaccf92b6ceae71c48364c1e58568d46751766` |
| `tools/math_fixture.py` | `04ffbe87858639043b31335a4550a4bef07247fb300a30b83d9589a76b3330c1` |
| `tools/tests/test_audit_docs.py` | `7c540f3841fc3850cc589094ed2a0c536af4fbfd87df99284a082ea615a8a5e4` |
| `tools/tests/test_math_fixture.py` | `183d791ab5fd996cc3ecfce697211c58e8acde4348b30e47f22520d1e684bcf5` |
| Protected `research/integrator/math-fixture.json` | `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93` |

Actual runtime was Python **3.12.6** (`python3`). The fixer report was read as context only; this review independently imported and invoked the public helper functions and copied/current CLI. No pytest was used.

## Executed verification

Exact primary commands and observed results:

- `python3 -m unittest discover -s tools/tests -v` — **51 tests, 51 passed, exit 0** (`Ran 51 tests in 0.563s`).
- `python3 tools/audit_docs.py --workspace` — **exit 0**, 117 Markdown documents in the checkout before this report was created, `fixture_problems: []`, `document_problems: []`.
- `python3 -m tools.math_fixture` — exit 0; captured stdout was **1,347 bytes and byte-for-byte identical** to the protected fixture. Both SHA-256 values were `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`. `python3 -m json.tool research/integrator/math-fixture.json` also exited 0.
- `python3 /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-independent-probes.py` — passed its positive and rejection assertions. The probes ran on actual imports/current helper APIs and a copied public CLI in scratch only.

Collected test names programmatically and compared them to both saved identity lists. All **45/45 baseline names are preserved**; the six exact added identities match the final identity list; the collected suite has 51 unique tests and no duplicates. No tests were omitted or lost.

Independent public API probes confirmed:

- Equal zero scores with nonuniform prior `[0.9, 0.1]` preserve that prior under `bounded_exponential_weights`; a nonuniform canonical fixture recomputed with `tau * prior[i]` is accepted by `full_fixture_problems`. This matches `MATH.md`'s multiplicative-prior expression; aggregate and score controls returned their ordinary valid results.
- The near-tie apportionment input `[1, 1, 1.0000000000000000000000000000000000000001]` awarded the residual to index 2 at Decimal precisions 28, 80, and also 6. Results matched an independent `Fraction` quotient/remainder oracle. Same-fraction tie ordering, uniform thirds, tiny/large raw values, and a nine-entry valid apportionment matched the oracle and summed exactly to WAD. Empty, zero-total, negative, boolean, and nonfinite values rejected. The bounded update accepted a positive eight-member roster and rejected a normalized nine-member roster at its cap.
- Math API invalid controls rejected wrong five-bin shapes, sub-floor probabilities, boolean/nonfinite vectors, zero roster weights, mismatched lengths, invalid parameters, and bad apportionment totals with `ValueError` rather than returning a scored result. A valid five-bin score and weighted aggregation worked.
- Link API controls accepted `/MATH.md` from project-root semantics and same-origin/explicit `github.com` capture URLs. `/../outside.md` remained outside-root, `p-a-c-t.github.com` was rejected (no suffix/lookalike acceptance), and an escaping capture mapping returned a structured `invalid_artifact_origin` issue. The actual CLI positive synthetic workspace returned exit 0 with JSON and no stderr; the existing tests' escaping-origin CLI cases returned controlled exit 1/JSON without traceback.
- The current fence parser rejected invalid JSON with a closer carrying language info as `mismatched_json_fence` plus `invalid_json_fence`; the malformed-closer CLI regression is also included in the passing suite. Fenced `json` inside an unclosed outer text fence did not evade structural fence reporting.

## Findings

### Important — positive roster weight can be silently rounded to zero

**Location:** `tools/math_fixture.py:87-101` (the WAD cumulative-boundary allocation); contract at `MATH.md:170, 188`.

Reproduction through public `bounded_exponential_weights` with a valid positive unit-sum prior `[Decimal("1e-30"), Decimal("0.999999999999999999999999999999")]`, equal zero scores, `eta=0.2`, `tau=0.1`, and `loss_cap=2` returns `[Decimal("0"), Decimal("1")]`. The returned total is exactly one, but the first positive roster weight has disappeared without an error. The specification says stored weights remain positive and that an epoch must fail rather than silently erase roster weight when rounding cannot preserve the positive lower bound. This is not a sum-partition failure; exact WAD mass alone does not satisfy that positive-weight invariant. The helper should reject this rounded-zero case (or otherwise guarantee the specified positive bound) and have a regression for a small positive prior.

### Minor — malformed captured-link URL crashes the workspace CLI

**Location:** `tools/audit_docs.py:132-149`; in particular `urlsplit(target)` at line 132 is outside a `ValueError` handler.

In a copied scratch workspace with a valid captured origin, a Markdown link target `https://[::1` caused the actual `--workspace` CLI to exit 1 with an uncaught `ValueError: Invalid IPv6 URL`, a traceback on stderr, and empty stdout instead of its structured audit JSON. A benign same-origin target in the same setup exited 0 with valid JSON. This is a malformed-document robustness issue, not evidence of a URL-origin bypass. Convert parse failures to a structured invalid-link issue and continue/report a controlled nonzero result.

**Counts: 0 Critical, 1 Important, 1 Minor.** The Important defect is sufficient for `REQUEST_CHANGES` within this helper snapshot.

## Scope and write record

The report is limited to `tools/audit_docs.py`, `tools/math_fixture.py`, `tools/tests/test_audit_docs.py`, and `tools/tests/test_math_fixture.py`, with the canonical fixture protected and byte-verified. The only project file created or modified for this review is `verification/HELPER-QUALITY-APPROVAL.md`; probes and intermediate artifacts are under `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch`. The repaired original concerns remain closed in the tested snapshot: multiplicative-prior update, exact Fraction largest-remainder apportionment, structured origin-path escape rejection, project-root link handling, and full-fixture recomputation all passed independent controls.

No universal mathematical proof, security audit, corpus-safety guarantee, factual/citation verification, copyright/license judgment, product/LP economics, Solidity, integration, deployment, profitability, or prize claim is made. No network, private data, secret, project/account ID, remote source, chain, or product integration was inspected or exercised.