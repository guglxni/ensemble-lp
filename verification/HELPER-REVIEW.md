# Scoped helper review: documentation audit and Decimal reference

## Verdict

**Scoped verdict: useful and generally careful documentation/reference helpers, but not fail-closed across their claimed input surface.** The standard 13-test suite passes, the checked-in fixture passes, and independent public-CLI controls confirmed a benign workspace exits 0 and a missing local Markdown target exits 1 with structured JSON. Separate defective probes exposed CLI false negatives for malformed fence closers and off-origin absolute links in captured-reference docs. The fixture validator correctly catches ordinary bad mass and below-floor inputs, but validates only three q vectors; invalid supporting math fields are ignored. The Decimal math helper itself does not enforce the q floor or fixed five-bin domain. These are helper-scope gaps, not claims about an unimplemented protocol.

No product Solidity, UI, server, economic behavior, deployed state, factual-source accuracy, live URL reachability, or security-audit conclusion is assessed here. The specification explicitly says the Decimal fixture is not a product implementation (`MATH.md:382-393`).

## Evidence and exact commands

- Current source SHA-256:
  - `tools/audit_docs.py`: `abd04db79453ca539e1426b5bedf62257f1ba809ad40c37514b67740f696ab99`
  - `tools/math_fixture.py`: `a7c8ffa593f9df3e3611df0af7549a8bb925f8915aa90a308fc7ff22fbd3e0d5`
  - `tools/tests/test_audit_docs.py`: `44d0cedc23acf30c768e852205cfd50b5c00aacd6b35776d676645bc70a274b6`
  - `tools/tests/test_math_fixture.py`: `64b86dc24dfb2de3e38d29a1bc37599cf605e697e20ba51f36b2ce1161eaae48`
- `python -m unittest discover -s tools/tests -v`: **13 tests ran, all passed**, exit 0.
- `python tools/audit_docs.py --workspace`: **112 Markdown documents**, zero fixture/document problems, exit 0. This is the actual CLI result, not just the saved `verification/audit-docs.json` claim.
- `python tools/math_fixture.py`: parsed stdout had 18 keys and exactly equaled checked-in `research/integrator/math-fixture.json`. The generator prints output; it does not write the canonical fixture (`tools/math_fixture.py:135-146`).
- Isolated scratch workspaces invoked the copied actual public CLI with `--workspace`; direct child return codes were checked (negative signal codes treated as errors) and stdout parsed as JSON. Benign valid link/JSON -> exit 0; missing-link mutation -> exit 1 with `missing_relative_target`; invalid JSON body with a proper fence -> exit 1 with `invalid_json_fence`.

## Findings

### 1. High confidence: malformed JSON fence closers are missed

At `tools/audit_docs.py:94-113`, fence balance is computed as parity of lines whose trimmed text begins with triple backticks. The JSON state machine closes only on a line equal to exactly `` ``` `` (`:101-113`). A defective document with an opening `json` fence, invalid JSON body `{"broken": }`, then a mismatched `python` fence and a final closing fence has an even fence count; the `python` line is not recognized as the JSON closer and the invalid JSON body is silently left unreported. Reproduced through actual `--workspace`: exit **0**, `document_problems: []`. The same invalid body with a proper plain closing fence is rejected. This is a concrete false-negative in the JSON-fence check. The code also recognizes only exact lower-case `json` openers, which may be intentional narrow scope, but fence pairing should be structurally consistent.

### 2. High confidence: captured-reference origin guard lets Markdown external links escape

At `tools/audit_docs.py:64-76`, URL-like tokens with a scheme or `//` are skipped at `:69` before captured-origin checking. Thus an allowlisted captured reference can contain `[escape](https://evil.invalid/path)` and get no `invalid_upstream_link`, although the same-origin rule at `:71-76` is documented and the test claims to preserve that boundary (`tools/tests/test_audit_docs.py:91-108`; `research/artifact-origins.json:16-20`). Reproduced by actual workspace CLI: `research/raw/capture.md` with an explicitly mapped `https://example.invalid` origin and an absolute link to `https://evil.invalid/path` produced exit **0**, no document problems. This validates neither external links nor the same-origin constraint for absolute URLs. Ordinary docs still treat external URLs as out-of-scope and skip them, consistent with checking only local relative links there.

### 3. High confidence: CLI ignores fixture fields that generator/docs treat as important

`normalized_sums_and_floor` checks only `q_A_initial`, `q_A_deliberate_change`, and `q_B` (`tools/audit_docs.py:133-161`); main bases success on those problems (`:164-197`). I mutated the fixture's supporting `prior_weights` to all zero, `observed_outcome_for_math_example` to all zero, `eta` to negative, `tau` above 1, `loss_cap_D` to `NaN`, and `weights_after_round` to `999`. Actual CLI with `--workspace` reported exit **0** and no problems. These fields are generator inputs/results and described as meaningful (`tools/math_fixture.py:112-132`; `MATH.md:124-129, 161-174`), yet canonical fixture correctness is not checked end-to-end. This does not show the generated canonical values are wrong; it shows CLI validation is narrower than a broad “math fixture” audit would imply.

### 4. Medium: q validation contracts differ between CLI and Decimal reference

- `tools/audit_docs.py:133-161` checks vector length 5, finiteness, exact sum, and the `1e-6` floor. It does not explicitly reject JSON booleans before `Decimal(value)`; booleans are coercible to 0/1, though a five-bin vector with a boolean 1 will ordinarily also fail the positive floor on its other entries.
- `tools/math_fixture.py:27-35` checks a nonempty list/tuple, positivity and sum exactly one, but not the documented five-bin shape or `Q_FLOOR` declared at `:11`. Direct calls accepted a q containing `1e-7` and returned a finite score; aggregation accepted it too. This differs from the specification's stated `[q_min,1]`, K=5 domain (`MATH.md:78-95`) unless helpers intentionally support generic vector dimensions and leave admission constraints elsewhere. No such wrapper gate exists in these helper functions.
- Potential rounding contract mismatch: `apportion_wad` requires an exact-sum-one probability vector, floors `value * WAD`, then distributes the remainder (`tools/math_fixture.py:100-109`); docs describe apportionment as `floor(x_k W / Z)` for generic unnormalized x (`MATH.md:189-195`). Current fixture does not test non-unit x. I did not count this as a demonstrated wrong result because the helper may intentionally require normalized q; docs should clarify the contract or test normalization separately.

### 5. Medium: tests miss key public failure modes

The 13 tests provide useful regressions for weighted aggregation, higher-score direction, exact mass, basic invalid vectors, local links, one malformed JSON body, description length, and origin classification. But `test_captured_source_root_link_uses_declared_origin` covers only a root-relative same-origin path, not off-origin absolute URLs. Fence tests cover a bad body with a valid closer, not malformed/mismatched closers. Math tests do not cover all-zero old weights, boolean coercion, nonfinite/oversized exponent inputs, `apportion_wad`, the q floor in the math reference, or CLI validation of supporting score/update fields. The test named `test_largest_remainder_correction_has_integer_wad_mass` manually reconstructs thirds arithmetic rather than exercising `apportion_wad` (`tools/tests/test_math_fixture.py:45-53`).

## Positive observations and limits

- Decimal conversion explicitly rejects booleans and non-finite scalars (`tools/math_fixture.py:15-24`); vectors enforce sum and positivity and permit zero only where requested (`:27-35`).
- `aggregate` rejects zero-total prior weights through `_vector(... allow_zero=True)` plus sum-one validation (`:38-46`); correct for its normalized prior-input contract, not arbitrary unnormalized weights.
- `bounded_exponential_weights` checks the curator cap, finite inputs, positive eta, bounded tau, nonnegative cap, clamps losses, uses the expected sign, and partitions exactly WAD (`:63-97`). Existing sign-order regression passes.
- Local link resolution checks traversal after URL decoding and resolved symlinks against workspace root (`tools/audit_docs.py:79-88`). Artifact mapping constrains candidates to `research` and explicit HTTPS/classification (`:30-54`). JSON blocks that are correctly delimited are parsed with `allow_nan=False` validation (`:104-110`).
- Helpers do not verify source facts, remote reachability, license permissions, Solidity ABI/fixed-point behavior, execution, economics, or production product behavior. The CLI's printed scope excludes several of these (`tools/audit_docs.py:167-170`).

## Remaining unknowns

- Whether intended docs validation should cover every fixture field or only three q vectors; current code and artifact name imply a narrow vector validator, while the canonical generator emits scores, losses, priors and updated weights too.
- Whether generalized vector lengths and sub-floor probabilities in reusable Decimal math functions are deliberate or unintended given the D0 specification.
- Whether `apportion_wad` should support unnormalized raw values as the spec formula states or only normalized q.
- No full factual/citation correctness audit, external reachability/license check, product-code review, economic validation, or future chain behavior is established.

## Scope and change record

No project source, tests, fixtures, retained checkout, or existing report was modified. The only created project file is this review, `verification/HELPER-REVIEW.md`. Temporary probes/workspaces were created under `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch`. Repository root is not a Git worktree, so Git diff/status could not establish changes; source paths were read-only in this task. This is a scoped helper quality review, not a security audit, protocol verification, or deployment certificate.
