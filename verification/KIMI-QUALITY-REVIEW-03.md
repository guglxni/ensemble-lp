VERDICT: REQUEST_CHANGES

# Kimi K3.1 Pro independent quality/security review 03

## Decision and scope

The backend, frontend, arithmetic, dependency, and ordinary documentation gates pass on the exact specification-passed snapshot. However, **one IMPORTANT documentation-audit containment defect remains**: auxiliary JSON symlinks are read outside the workspace, and a document replaced after its containment check is read from the new outside target. These are reproduced public-path behaviors, not hypotheses. U2 must not be marked complete and U3 must not start on this verdict.

No CRITICAL issue was found. The audit issue requires local filesystem control or a local race and is not a claim of remote exploitability. It is nevertheless IMPORTANT for this gate because the requested helper boundary explicitly requires containment, no outside reads, and truthful negative controls; the outside-metadata case can silently change an audit result, and the race can copy outside content into findings.

Three MINOR/non-blocking items are recorded separately below. Backend Decimal/Fraction/WAD arithmetic, calibration saturation and fail-closed rounding, frontend response containment and React concurrency did not reveal another important defect in the documented local synthetic U1/U2/helper scope.

Only this report was written in the project. Probes, copied dependencies, test/build outputs, and JSON evidence were confined to `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-kimi-quality-review-03-g9h8mqin`. No source, test, documentation, configuration, manifest, lockfile, Git state, credential, wallet, chain, deployment, publication, package installation/update, AGENTS.md, or CLAUDE.md change was made. There is no Git repository.

## Blocking finding

### Q01 — IMPORTANT — Documentation audit containment is incomplete for auxiliary files and check/read races

**Locations:**

- `tools/audit_docs.py:94-100` — `artifact-origins.json` is checked with `exists()` and then read by pathname without a symlink or root-containment check.
- `tools/audit_docs.py:61-68` and `:167-175` — document containment is checked before `audit_links()` reopens the pathname; the opened object is not bound to the checked object. The separate readers at `:236-240` and `:298-301` have the same check/read design.
- `tools/audit_docs.py:532-534` — the canonical fixture is read by pathname without rejecting a symlink or checking containment.

**Independent reproduction:**

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python3 \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-kimi-quality-review-03-g9h8mqin/audit_probe.py
```

The probe used only synthetic files under reviewer scratch and called the real `audit_links()` helper and real audit CLI:

1. **Outside origin-metadata symlink:** `research/artifact-origins.json` pointed to an outside JSON file declaring an origin for `research/raw`. An inside capture containing a root-relative upstream link returned `issues: []`. The outside data therefore changed link semantics and produced an apparent pass; the expected containment failure would be a structured `invalid_artifact_origin` finding.
2. **Post-check document swap:** immediately after the real `artifact_origin()` containment check returned, the ordinary document was replaced with a symlink to an outside Markdown file. `audit_links()` read the outside content and emitted `target: "OUTSIDE_SENTINEL.md"`, proving that outside bytes reached the audit result.
3. **Outside fixture symlink:** the CLI accepted a valid fixture through an outside-root symlink, exited **0**, reported one ordinary document, and returned `fixture_problems: []`.
4. **Benign controls:** an unchanged ordinary document returned no issues. Two ordinary-only CLI runs both exited **0**, scanned exactly one document, and emitted byte-identical stdout.

The saved output is `audit-probe-output.json`, SHA-256 **`4f3b7f2b579250a4042ed7b37c8cd8ed0e7dc30a77d0cf705803c6171f44bae3`**. No real secret or outside user file was used; the sentinel was reviewer-created.

**Impact and preconditions:** a writer able to place symlinks in an audited tree can make the helper consume outside JSON without a finding. A writer able to race a document pathname can make it consume outside Markdown and disclose link-target text in structured output. This violates the helper's stated local containment boundary even though it does not create a public-network attack path.

**Smallest fix:** route document, origin-metadata, and fixture reads through one contained-open policy. Reject symlinks/non-regular files, verify root containment, open with no-follow semantics where supported, verify the opened descriptor's identity against the contained path, and read from that descriptor rather than reopening the pathname. Reuse one captured document snapshot across link/fence/frontmatter checks so separate audits cannot observe different bytes. Add public CLI regressions for outside metadata and fixture symlinks, a deterministic post-check document-swap regression, and unchanged benign controls; assert structured findings, deterministic counts, and absence of outside sentinels/absolute targets.

## Minor, non-blocking findings

### Q02 — MINOR — Invalid UTF-8 aborts the audit CLI instead of producing a structured document error

**Locations:** `tools/audit_docs.py:174`, `:240`, `:301`, and the uncaught per-document loop at `:546-553`.

**Reproduction:** the same `audit_probe.py` wrote a two-byte invalid-UTF-8 Markdown file in an otherwise valid disposable workspace. The real CLI exited **1**, stdout did **not** begin with JSON, and stderr contained `Traceback` and `UnicodeDecodeError`. It fails closed, so this is not a false audit pass, but it violates the structured-error/diagnostic goal and exposes local stack paths.

**Smallest fix:** catch `OSError`/`UnicodeError` at the per-document read boundary, append a deterministic `unreadable_document` finding containing only the safe lexical in-root path, continue auditing other ordinary documents, and retain a nonzero final exit. Add invalid-UTF-8 and disappearing-file controls.

### Q03 — MINOR — Nonstandard `NaN` JSON is rejected as a schema error rather than `INVALID_JSON`

**Locations:** `backend/ensemblelp/api.py:119` and `:131`.

**Reproduction:** `backend_probe.py` posted `{"schema_version":NaN,"forecasts":[]}` to the real forecast endpoint. Python's permissive JSON decoder accepted the constant; the endpoint returned HTTP **400** with `INVALID_SCHEMA` and `fields: ["schema_version"]`. This remains fail-closed and creates no unsafe state, hence MINOR, but the transport contract says JSON only and provides `INVALID_JSON` for malformed JSON.

**Smallest fix:** decode request bodies with a `parse_constant` rejection policy and map that failure to the existing bounded `INVALID_JSON` envelope on both POST endpoints, or explicitly document the current taxonomy if changing it is out of scope.

### Q04 — MINOR — One direct frontend development dependency is unused

`frontend/package.json:19` declares `@testing-library/user-event`, but the authoritative TS/TSX tests use `fireEvent` and contain no `user-event` import. This is not a runtime vulnerability; removing the unused direct pin would reduce maintenance and audit surface. The other direct backend/frontend dependencies have a declared runtime, test, transport, typecheck, or build role.

## New backend and frontend adversarial evidence

### Backend public API

Command:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. backend/.venv/bin/python \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-kimi-quality-review-03-g9h8mqin/backend_probe.py
```

Saved output: `backend-probe-output.json`, SHA-256 **`dbfd7837b864cf44847fdce4226170c3d056bce98cd7d3b3b023ecab55858b77`**.

- Benign exponent-form forecast returned HTTP **200**, preserved exact request strings, produced aggregate `['0.1','0.15','0.3','0.225','0.225']`, and conserved exactly `1000000000000000000` WAD.
- New maximum-exponent `eta = "1e999999999999999999"` with `tau = "1"` returned HTTP **200** and preserved nonuniform priors as WAD `['300000000000000000','700000000000000000']`.
- New maximum-exponent equal-score loss-cap control returned HTTP **200** with equal WAD weights. An exponent beyond Decimal's representable maximum was separately rejected with a structured 400 during probe development, not treated as a valid control.
- Deep 1,100-level nested arrays returned bounded HTTP **400** schema envelopes on both POST endpoints, not unexpected 500s.
- Exact Fraction aggregation, largest-remainder apportionment, comparison-based cap clamping, saturation branches, cumulative WAD allocation, and zero-WAD epoch failure were source-reviewed and exercised by the complete suites plus these controls. No silent zero/success fallback was found.

### Actual frontend parser/UI path

A reviewer-only scratch test drove the real `App`, API client, parsers, and components through jsdom:

```sh
npm run test -- --run src/test/quality03.review.test.tsx \
  --reporter=json --outputFile=<scratch>/quality03-ui-report.json
```

Result: **1 file, 5 passed, 0 failed/pending**. Report SHA-256: **`2317f069e8d82d0dcddbddf84a047eb4e3b4a39d810b39a87b76a12cd1609a62`**.

- A valid demo followed by a duplicate-curator-ID malformed HTTP 200 preview produced visible `INVALID_RESPONSE`, identified `response.forecasts.1.curator_id`, retained the 30% last-good target, and rendered neither 35% nor a zero fallback.
- Large-coefficient exact exponent decimals such as `350000000000000000e-18` passed the real parser/UI, rendered 35%, and preserved the exact table string. An initially mis-scaled reviewer fixture was correctly rejected as out of domain and was corrected before the final run; it was not a product failure.
- Editing while an earlier preview was pending preserved the later dirty values, rendered the earlier successful response as STALE, and re-enabled submission.
- Clicking Retry while that retry was already pending did not issue a duplicate request.
- Unmounting aborted an in-flight preview.

Source review also found correct request-ID/abort guards, last-successful roster baselines, dirty/stale semantics, deterministic focus/ref behavior, bounded diagnostic strings, exact BigInt/WAD conversion, and no `dangerouslySetInnerHTML`, `innerHTML`, eval, generated-JS runtime edge, external URL, wallet, transaction, or deployment path.

## Executed full gates and actual results

Commands ran from the project root except frontend commands, which ran in the hash-matched disposable frontend copy with its own copied `node_modules`. No package was installed or updated.

| Command/check | Exit | Actual result |
|---|---:|---|
| `PYTHONDONTWRITEBYTECODE=1 backend/.venv/bin/python -m pytest backend/tests -q -p no:cacheprovider` | 0 | **67 passed** in 0.21s |
| Backend `--collect-only -q` | 0 | **67 tests collected**; named node IDs inspected |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools/tests -v` | 0 | **59 passed**: 41 audit + 18 math; 0 failed/skipped |
| Frontend `npm run test -- --run --reporter=json --outputFile=<scratch>/vitest-report.json` | 0 | **5 TS/TSX files, 35 passed**, 0 failed/pending; ApiValidation 7, App 18, modulePolicy 2, parsers 7, styles 1 |
| `npm run typecheck` | 0 | `tsc --noEmit --pretty false`; no diagnostics |
| `npm run build` | 0 | Vite 8.4.0; **26 modules**; three outputs |
| `ruff check --no-cache backend/ensemblelp backend/tests tools` | 0 | All checks passed |
| `backend/.venv/bin/python -m pip check` | 0 | No broken requirements |
| Installed distributions versus `requirements.lock.txt` | 0 | **24/24 pins matched** |
| `pip-audit -r backend/requirements.lock.txt --progress-spinner off` | 0 | No known vulnerabilities found at review time |
| `npm ls --depth=0` / full `npm ls --all --json` | 0 | All 13 direct pins matched; dependency graph consistent |
| Programmatic npm lock inspection | 0 | 145 package entries; 144 nonroot versioned entries; **0 missing integrity fields** |
| `npm audit --json` | 0 | **0 vulnerabilities** across reported full scope: 144 total, 4 prod, 141 dev, 49 optional, 11 peer |
| `npm audit --omit=dev --json` | 0 | **0 production-scope vulnerabilities**; metadata still enumerates the full 144-package graph |
| `PYTHONDONTWRITEBYTECODE=1 python3 tools/audit_docs.py --workspace` | 0 | **197 declared and enumerated**, zero ordinary fixture/document findings; Q01/Q02 adversarial cases remain outside this clean-tree result |
| Gitleaks over all 82 declared files, redacted | 0 | **0 candidates** over 559,392 bytes; default package-lock exclusion noted |
| Gitleaks `--pipe` over `frontend/package-lock.json`, redacted | 0 | **0 candidates** over 76,443 bytes; no candidate values reproduced |
| Generated-artifact comparison after test/typecheck/build | 0 | **18 live + 18 scratch = 36/36 unchanged** |
| Live versus scratch `dist` hashes | 0 | **3/3 byte-identical** |
| Final `lsof` checks for TCP 5173/8000 | 1 expected | No listeners; no server was started by this review |

The full Vitest JSON report SHA-256 is **`f5489af0a378496fb62f4157f0659cca5773ce350c5c76584e3e8f1e780da005`**. Gitleaks' empty JSON report SHA-256 is **`37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570`**.

Build outputs, identical live and scratch:

- `dist/index.html`: 556 bytes, SHA-256 `3c6cb68dd1dbb5e3e1cab88cd8f3f13e273a6ebea852969dd0bbe064bf8746c2`
- `dist/assets/index-B49tq4XS.css`: 12,402 bytes, SHA-256 `beb1443884ca2332240ea25aae7356c57f35053c58b9c490e0be1e4d0c2288f2`
- `dist/assets/index-DY_VxkP6.js`: 247,733 bytes, SHA-256 `1812c3fd977b09060ac4c23011d357b894924dd204c3c7bcb8cef6261de669bb`

Runtime observed: backend Python 3.12.6, Node 26.7.0, npm 11.19.0, Ruff 0.15.0, Vitest 5.1.2, Vite 8.4.0.

## Snapshot and integrity verification

Authoritative manifest: `verification/KIMI-REPAIRED-MANIFEST.json`.

- Independently measured manifest SHA-256: **`fa5cded5cd07b053d34facc27a0fdc3bb8692824baa967330f1264f50026ea17`**.
- Specification review SHA-256: **`0a453aa8fca602f12e5b4810a2d4b86787d09d64f1cefa2f9eb596140ed638e2`**.
- Initial and pre-report final checks each measured **70 file entries + 12 evidence entries = 82/82**, totaling **635,835 bytes**, with **0 missing, symlink, byte-count, or hash mismatches**.
- Classification count matched: **52 first-party source/config + 18 generated/non-authoritative** files.
- Canonical fixture SHA-256 remained **`3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`**.
- The 197-document ordinary audit count is the actual current count, one more than the specification review's 196; the authoritative 82-entry source/evidence manifest nevertheless remained byte-identical. This report is not part of that manifest.
- No manifest entry changed during this review.

## Non-blocking residual local-only limits

- The API intentionally has no authentication, public ingress design, request-body cap, fetch timeout, or curator-ID length cap. Unbounded nonempty IDs are contract behavior and the frontend preserves them. Deep/large payloads can still consume local resources; the bounded deep control returned 400, but this is not a public denial-of-service defense. Loopback-only deployment is essential.
- Missing/corrupt canonical-fixture behavior remains a local operational limit. Q01 separately blocks outside-symlink acceptance; this residual does not excuse that reproduced containment defect.
- The Python lock pins versions but not artifact hashes. `pip check`, 24/24 installed-version matching, and pip-audit establish consistency/advisory evidence, not byte-authenticated installation. The npm lock contains integrity fields.
- Advisory and secret scans are point-in-time bounded checks, not proof of absence of vulnerabilities or credentials. No historical broader-repository secret candidates were opened or reproduced.
- Coordinator real-loopback browser receipts were reviewed as history. New UI probes here used the real parser/App under jsdom; this review did not repeat visual geometry, screen-reader, contrast, or physical-device testing.

**This review is not, and any later APPROVED verdict under this local gate would not be, production, protocol, economic, deployment, wallet, transaction, screen-reader/contrast, or public-network certification.** No real protocol, wallet, transaction, deployment, economic, APY/TVL, external-provider, or production behavior was exercised or approved. U2 completion and U3 startup remain blocked until Q01 is repaired and the exact changed snapshot passes fresh specification and quality/security review.
