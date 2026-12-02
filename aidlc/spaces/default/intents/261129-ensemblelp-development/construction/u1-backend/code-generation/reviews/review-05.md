# U1 backend independent specification acceptance review — JSON-safe Unicode repair

**Verdict: REQUEST_CHANGES**

The Unicode/JSON repair itself passes independent raw-byte checks: escaped lone-surrogate IDs, ordinary non-ASCII, non-BMP and control strings survive both preview endpoints; forecast digests match the frozen canonicalization; and successful/error responses are ASCII-safe and parseable. The backend and helper suites and locked dependency checks pass. Two narrow acceptance/documentation discrepancies remain: both endpoints reject a whitespace-only but nonempty curator ID despite the clarified nonempty-string contract, and the README still points to review-03 as the current spec review. No source, test, fixture, README, contract, or other project file was modified; this review is the only intended write.

## Hash-bound snapshot

The workspace has no repository-root Git metadata; `git status`/`git rev-parse HEAD` cannot establish a commit or diff. Verdict is bound to the measured bytes below. All source/test manifest entries were independently compared with `source-manifest.json`; each matched. Contract and fixture hashes also match the manifest.

| File | SHA-256 |
|---|---|
| `docs/development/API-CONTRACT.md` | `d225c41f8ed6ccee4e238d1b2ba6aec502f8988888c9fe26450eab932f7939a7` |
| `docs/FRONTEND-BACKEND-MAPPING.md` | `c931750d398737ae46730843a6784c866b463a5dabee535927bb621d0f0945cb` |
| `MATH.md` | `9eb78791160ce7b0a70e2c7b2773d2f228e7b5519775e5f0df8bf65b37e6ebba` |
| `DEVELOPMENT.md` | `0a14998a32851be994097dbe9df640e4ea8e931719aa14c41656268c7850a79a` |
| `PRD.md` | `d06c268e59a71b0b7a2e21a0eaed97bebdad510cd5b273296cd06190569a306b` |
| U1 functional design | `119f60ea2f24c5ed4853cde9b5fa5f38222ed4b8481836f644d60fbc7852a987` |
| U1 code-generation plan | `ad92f6669ff0d9dc096cec15f93170985402d53a4c3741e2ac65ee837a5d3e29` |
| U1 test instructions | `2a92445d560fafffc4429d261d8f8ffba2f2c667afe94df8185cc267d2080b44` |
| U1 `source-manifest.json` | `98662a7d97e539743c914d87d23ad91afe5a6280c7694b9c5dd6eb2114e920d6` |
| `backend/ensemblelp/api.py` | `e1212661b1dd1cab2352636610dd0f639bc6d07c750714b8dee3f68d65d986d1` |
| `backend/ensemblelp/domain.py` | `935d7c49e3a17f666c2a69b3391dfe809f700f783ae7d8658d147c231e9230d8` |
| `backend/ensemblelp/calibration.py` | `9eb0cfabd7e4024e5ab45e45fab1b60e6872e1ea3f0fae6540a08da28cda6b08` |
| `backend/ensemblelp/fixtures.py` | `fa85500d6155893f8b55036453e798ffc916e5a328e0c8c125c53c3aabe192e4` |
| `backend/ensemblelp/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `backend/requirements.txt` | `b16e51cf6d62b51dcf35f6369f94aea0a797a5272937269ed5f53f4dae9b4f42` |
| `backend/requirements.lock.txt` | `7f23b4e9aa04e4a7ac53de9e9f6e3f65b1e8842ab16aee28fb464d902b67b45c` |
| `backend/README.md` | `5c6822f120381eb125bcb24338fb71666ff633a1b6250f538d4511e0038d6315` |
| `research/integrator/math-fixture.json` | `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93` |
| `backend/tests/test_api.py` | `6b5975d33c90046dd6e63f0e630db9727ca2f29a855763c7c9b499bf3288fbe8` |
| `backend/tests/test_calibration.py` | `700495bd0feba586d7bd618774508d66a92dcbaad9ad6bc51805fbb950beaa4c` |
| `backend/tests/test_calibration_boundaries.py` | `69b81383f684d9bc4509e65eed1b848d83589e8989bec90d4fd969a26b2785f6` |
| `backend/tests/test_calibration_fixture.py` | `9a1ee0be626d44de88c9cf2ba9e394a432239440f289fd68af00a1d8d28896f2` |
| `backend/tests/test_calibration_validation.py` | `994f7b5be8123797dbb84b195bfb852173b6213984fdc3cfcc36309e55830d27` |
| `backend/tests/test_fixture.py` | `67af1f2e60630addd0c05d58485e2857d5d96f02b42d81a727e0294970cfeb34` |
| `backend/tests/test_forecast.py` | `a7b0647af53e13b910097dfa3bc9047624cc567a60e06c05da89b4fe2644bb26` |
| `backend/tests/test_forecast_validation.py` | `c4b1f2a5b8ce6dc84f3518b777c376ce8c833cfc6eca3c3160ee9caedb821af1` |
| Prior `review-04.md` | `f3f86ad02d5e576387f6c9d63590fbebdabc541f6c2f9c0acbb5684e72ae3503` |

## Findings

1. **P3 — Whitespace-only IDs are rejected although the frozen/clarified contract allows any nonempty string and requires preserving IDs.** `backend/ensemblelp/domain.py:107-109` and `backend/ensemblelp/calibration.py:47-48` use `not curator_id.strip()` as the emptiness check. Public reproduction: submit an otherwise valid forecast with `curator_id: "   "` and `weight: "1"`, or a valid calibration request with prediction IDs `"   "` and `"bob"`. Both return HTTP 400 `INVALID_SCHEMA` (`curator_id must be a nonempty string` / `Each prediction needs a nonempty curator_id`) instead of accepting the nonempty string unchanged. The frozen contract §2 says only “Nonempty, case-sensitive, unique”; the coordinator’s clarified requirement says nonempty-string IDs are preserved. The value is not normalized, but this additional whitespace restriction narrows the specified input domain. **Required fix:** validate `curator_id != ""` (and type) without stripping/rejecting the value, preserving the exact string; add public endpoint tests for both preview routes and retain duplicate-ID behavior. If whitespace-only IDs were intended to be invalid, that restriction would need to be an explicit contract change, which is outside this review’s authorized scope.

2. **P3 — README current-review pointer is stale.** `backend/README.md:68` identifies `reviews/review-03.md` as “The current spec review” even though review-04 and this review-05 supersede it. This is directly visible in the current README and obscures which review applies to the final source hashes. **Required fix:** update/remove that current-review pointer after review-05 is recorded, while keeping old receipts clearly historical and linking the current hash-bound review.

## Unicode/JSON repair and API probes

All probes were sent through independent public `TestClient` calls using raw request bytes where encoding mattered, with `raise_server_exceptions=False`.

- **Forecast strings and digest:** escaped lone surrogate `"\\ud800"`, raw UTF-8 `"café"`, and non-BMP plus newline/tab/NUL (`"🧪\\n\\t\\u0000"`) each returned HTTP 200. Every response body was ASCII-only and parsed with `json.loads`; decoded IDs were unchanged. For each, the independently computed SHA-256 over `json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")` exactly matched `evidence.preview_digest`.
- **Calibration strings:** the same three ID classes each returned HTTP 200 with ASCII-only parseable response bytes and the exact decoded ID preserved in returned `forecasts`.
- **Error serialization:** an escaped surrogate in an extra forecast object key returned structured 400 `INVALID_SCHEMA`; ASCII escaping preserved the surrogate in the field path after JSON parsing. Calibration malformed schema containing surrogate keys also returned structured 400 `INVALID_SCHEMA`, ASCII-only parseable JSON, and usable `fields` (Pydantic reports `request` or the enclosing prediction path rather than echoing the non-Unicode key). No 500 or serialization exception reproduced.
- **Malformed inputs:** raw `{` and invalid raw UTF-8 each returned HTTP 400 `INVALID_JSON` with ASCII-only parseable JSON on both endpoints.
- `SafeJSONResponse` output was exercised through success and structured error paths; response rendering remained compact and ASCII-safe. No NaN/nonfinite output path was found in these endpoint responses.

## Rechecked U1 acceptance requirements

- **Suite and lock:** all rerun outcomes are recorded below. All 24 locked distribution versions matched installed metadata; `pip check` was clean.
- **Aggregation/WAD:** repeating-decimal public preview returned canonical `aggregate_q` strings equal to independently rendered WAD entries and exact WAD sum `1000000000000000000`.
- **Extreme input handling:** previously failing oversized forecast weights, q entries, calibration priors and observed-vector entries returned structured 400s with the expected `INVALID_WEIGHT`, `INVALID_FORECAST`, or `INVALID_OBSERVATION` codes and indexed fields. Boundary weight `1` remains accepted in the existing public regression.
- **Calibration math:** public nonuniform-prior result was independently recalculated in a 100-digit Decimal context; score differences were below `2e-62` and rounded WAD weights matched the oracle. Extreme finite eta/saturated losses returned 200 and exact WAD totals at `tau=0`, `tau=1`, and `tau=0.25`; equal-loss nonuniform prior `[0.3, 0.7]` was preserved exactly at tau `0`, `0.01`, `0.25`, and `1`.
- **Demo/fixture:** two demo responses were byte-identical. Mutating only the fixture’s synthetic observation in-memory changed the demo observation, scores, losses and updated weights; the canonical fixture bytes were not changed. Synthetic observation explanation, five values, named capabilities and closed integration gates remain present.
- **Errors:** existing API tests cover the contract error taxonomy, structured field arrays and root-object validation. New raw-byte probes confirmed malformed JSON/UTF-8 and surrogate-related error responses do not fail serialization.
- **Scope claims:** reviewed backend source, README and capability strings; no chain client, wallet, external API/provider call or economic result path was found. The synthetic-only, no-execution and unavailable-economics boundaries remain explicit. No chain, economic or deployment capability is claimed.
- **Documentation:** the old RED/GREEN and suite receipts in the README are explicitly historical where indicated, and a later current Unicode-repair gate lists 49 backend / 55 helper tests. The review-03 current-pointer at line 68 is the stale item reported above.

## Commands and actual results

Run from `/Users/aaryanguglani/Projects/ensemble-lp`:

- `backend/.venv/bin/python -m pytest backend/tests -q` — exit 0, **49 passed**.
- `python -m unittest discover -s tools/tests -v` — exit 0, **55 tests ran, all passed**.
- `backend/.venv/bin/python -m pip install -r backend/requirements.lock.txt` — exit 0.
- `backend/.venv/bin/python -m pip check` — exit 0, `No broken requirements found`.
- Programmatic lock audit — **24 expected, 24 exact; no missing/mismatched distributions**.
- Independent raw-byte endpoint probes — outcomes listed above; digest verified exactly; malformed body and UTF-8 cases returned structured 400s.
- Independent WAD, extreme-input, calibration-boundary/oracle and demo mutation probes — outcomes listed above.
- Manifest SHA verification — all source/test file hashes matched `source-manifest.json`; contract and fixture hashes matched their recorded values.
- `git status --short` / `git rev-parse HEAD` — unavailable because the workspace path has no Git repository metadata.

**Disposition:** the Unicode serialization repair and prior numerical/error-path repairs are verified on these exact hashes, but request the narrowly scoped ID-validation and README traceability corrections before recording U1 as fully accepted under the literal clarified specification. This is specification acceptance only; no independent quality or security review was performed, and this verdict does not constitute either one.