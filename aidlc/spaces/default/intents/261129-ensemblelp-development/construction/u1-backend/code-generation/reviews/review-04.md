# U1 backend independent specification review — final extreme-input repair

**Verdict: REQUEST_CHANGES**  
This fresh review is bound to the exact bytes hashed below. One independent, public-input HTTP 500 remains in calibration response serialization. The final weight/probability overflow repair and previously reported fixes otherwise passed the exercised public probes. Review-only: this report is the only file created or changed; no implementation, tests, fixture, other docs, or project instructions were edited. The workspace has no repository-root Git metadata, so there is no reliable HEAD/diff; the hashes are the snapshot identity.

## Blocking finding

1. **P2 — An escaped lone-surrogate curator ID passes documented validation and makes calibration preview return an unhandled 500.** `backend/ensemblelp/calibration.py:47-51` accepts any nonempty Python string as `curator_id`; `:147` copies that ID into the response. `backend/ensemblelp/api.py:117-122` handles request validation/calculation errors but does not protect response serialization. Reproduced through `POST /api/v1/calibration/preview` using an otherwise valid two-prediction payload, where the first ID is the JSON escape `"\\ud800"` (encoded as ASCII JSON with `ensure_ascii=True`), the second ID is `"b"`, q vectors `["0.1","0.2","0.4","0.2","0.1"]`, observed/reference `["0.2"]*5`, priors `["0.5","0.5"]`, `eta="0.2"`, `tau="0.01"`, and `loss_cap="2"`. `TestClient(app, raise_server_exceptions=False)` returns **500 Internal Server Error**. The JSON decoder accepts this syntactically valid escaped string, and the frozen contract requires only a nonempty string ID (§2, lines 31-39); it does not exclude this input. The same ID on forecast preview returns HTTP 400 `INVALID_JSON` because canonical digest encoding uses `ensure_ascii=False` and the resulting `UnicodeEncodeError` is caught as malformed input, also misclassifying valid JSON.

   **Required fix:** ensure escaped IDs are handled consistently without an unhandled 500—prefer a JSON-safe canonical digest and response serialization that preserves the JSON escape. If the implementation intentionally disallows non-scalar Unicode IDs instead, reject them at field validation with a structured field-specific `INVALID_SCHEMA` response and make that restriction explicit in the contract. Add public endpoint regressions for both forecast and calibration, asserting no 500 and the chosen exact response behavior. This is an acceptance blocker under the requested no-valid-input-500 criterion, despite the narrow edge case.

## Hash-bound review surface

SHA-256 measured from current bytes during this review:

| File | SHA-256 |
|---|---|
| `docs/development/API-CONTRACT.md` | `df644844aa9f995338dab67122b7ad8f641ae954a94ebb55d3338590ea489d8b` |
| `DEVELOPMENT.md` | `0a14998a32851be994097dbe9df640e4ea8e931719aa14c41656268c7850a79a` |
| `MATH.md` | `9eb78791160ce7b0a70e2c7b2773d2f228e7b5519775e5f0df8bf65b37e6ebba` |
| `PRD.md` | `d06c268e59a71b0b7a2e21a0eaed97bebdad510cd5b273296cd06190569a306b` |
| `aidlc/.../functional-design/functional-design.md` | `119f60ea2f24c5ed4853cde9b5fa5f38222ed4b8481836f644d60fbc7852a987` |
| `aidlc/.../code-generation/code-generation-plan.md` | `ad92f6669ff0d9dc096cec15f93170985402d53a4c3741e2ac65ee837a5d3e29` |
| `aidlc/.../code-generation/unit-test-instructions.md` | `2a92445d560fafffc4429d261d8f8ffba2f2c667afe94df8185cc267d2080b44` |
| Prior `reviews/review-01.md` | `ee53a1b7e7e2729133412706570dc85ad0b416f806d2e24b2af6044a595dacd` |
| Prior `reviews/review-02.md` | `80297264be938ec2a4a9e55036935be7b9011dee2b02fe453d75964ce5b2c2bc` |
| Prior `reviews/review-03.md` | `2fe2671d6b276678feccb8e2bdfaa7f889bc750ce85781e4a32b3f6dbf3d8ff8` |
| `backend/ensemblelp/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `backend/ensemblelp/api.py` | `37d5184ccb3ea4fbd0265a0451a10d20cfdad53158ac046633994d0da1c7c185` |
| `backend/ensemblelp/calibration.py` | `9eb0cfabd7e4024e5ab45e45fab1b60e6872e1ea3f0fae6540a08da28cda6b08` |
| `backend/ensemblelp/domain.py` | `b85a2c4a76f501b72d73dbba7952315f5e64bdbd16f98019cd3bc794827ba4f5` |
| `backend/ensemblelp/fixtures.py` | `fa85500d6155893f8b55036453e798ffc916e5a328e0c8c125c53c3aabe192e4` |
| `backend/tests/test_api.py` | `6b5975d33c90046dd6e63f0e630db9727ca2f29a855763c7c9b499bf3288fbe8` |
| `backend/tests/test_calibration.py` | `700495bd0feba586d7bd618774508d66a92dcbaad9ad6bc51805fbb950beaa4c` |
| `backend/tests/test_calibration_boundaries.py` | `69b81383f684d9bc4509e65eed1b848d83589e8989bec90d4fd969a26b2785f6` |
| `backend/tests/test_calibration_fixture.py` | `9a1ee0be626d44de88c9cf2ba9e394a432239440f289fd68af00a1d8d28896f2` |
| `backend/tests/test_calibration_validation.py` | `994f7b5be8123797dbb84b195bfb852173b6213984fdc3cfcc36309e55830d27` |
| `backend/tests/test_fixture.py` | `67af1f2e60630addd0c05d58485e2857d5d96f02b42d81a727e0294970cfeb34` |
| `backend/tests/test_forecast.py` | `a00e3968864ec0e95b7336e339344d52abba10abf5c55fd7a1961262badb45ac` |
| `backend/tests/test_forecast_validation.py` | `c4b1f2a5b8ce6dc84f3518b777c376ce8c833cfc6eca3c3160ee9caedb821af1` |
| `backend/requirements.txt` | `b16e51cf6d62b51dcf35f6369f94aea0a797a5272937269ed5f53f4dae9b4f42` |
| `backend/requirements.lock.txt` | `7f23b4e9aa04e4a7ac53de9e9f6e3f65b1e8842ab16aee28fb464d902b67b45c` |
| `backend/README.md` | `23343417d102720a9bceaa280c258ca45ec5e893d6b60e8126dccc86fa9c13a9` |
| Canonical `research/integrator/math-fixture.json` | `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93` |

## Re-review results

- **Third-repair overflow inputs:** independently submitted the review-03 forecast weights, calibration prior weights, and oversized probability entries through public preview endpoints. Forecast weights returned 400 `INVALID_WEIGHT`, `fields=["forecasts.0.weight"]`; calibration priors returned 400 `INVALID_WEIGHT`, `fields=["prior_weights.0"]`; oversized forecast q, observed, and reference entries returned 400 with `INVALID_FORECAST`/`INVALID_OBSERVATION` and indexed paths. No overflow 500 reproduced.
- **Boundaries and wrong sums:** one-member forecast weight `1` returned 200 with exact WAD aggregate; observation vector `["1","0","0","0","0"]` returned 200; zero prior in a multi-member roster rejected as 400 `INVALID_WEIGHT`. Ordinary forecast-weight, prior-weight and observed-vector wrong sums returned structured 400s.
- **Aggregation:** repeating-decimal weighted forecast returned `aggregate_q=["0.166666666666666667","0.233333333333333333","0.2","0.2","0.2"]`; independently rendered `aggregate_q_wad` matched exactly and summed to `1000000000000000000`.
- **Errors:** duplicate curator, malformed JSON, root-array/scalar schema cases all returned structured 400 envelopes with nonempty paths and the expected codes. The surrogate-ID behavior is the sole new finding above.
- **Demo/fixture:** repeated demo responses were byte-deterministic; fixture response matched `load_fixture()`. Mutating only the fixture observation to `["0.1","0.1","0.4","0.25","0.15"]` changed returned calibration observation, scores, losses, and updated weights. Observation explanation is explicitly synthetic and not a tick-time receipt; named local capabilities and closed integration gates are present. Canonical fixture hash stayed unchanged.
- **Calibration:** public ordinary nonuniform-prior result matched an independently calculated 100-digit Decimal oracle: WAD `[727945385336351292, 272054614663648708]`. `tau=0` and `tau=1`, equal-loss saturated nonuniform priors, unequal positive and negative saturated losses, and the review-02 extreme finite exponent case all returned 200; updated WAD totals were exactly `10^18`, with expected equal-prior preservation or lower-loss preference. No additional numeric overflow reproduced.
- **Dependency/docs:** `pip install -r backend/requirements.lock.txt` exited 0; all 24 locked distribution versions matched installed metadata; `pip check` was clean. README records historical counts as such and the current third-repair receipts as 42 backend / 55 helper tests; no stale success claim or new scope/economic claim found.
- **Boundary claims/scope:** inspected backend and README for chain, wallet, HTTP client/provider, or execution paths. No chain transaction, wallet signing, external API, real observation, or economic result is implemented or claimed; synthetic-only and closed-gate language remains intact. Local arithmetic evidence is not protocol/product behavior.

## Commands and actual results

From `/Users/aaryanguglani/Projects/ensemble-lp`:

- `backend/.venv/bin/python -m pytest backend/tests -q` — exit 0, **42 passed**.
- `python -m unittest discover -s tools/tests -v` — exit 0, **55 passed**.
- `backend/.venv/bin/python -m pip check` — exit 0, `No broken requirements found`.
- `backend/.venv/bin/python -m pip install -r backend/requirements.lock.txt` — exit 0; lock metadata check: **24/24** exact installed versions.
- Independent public `TestClient` probes — all results summarized above; escaped-surrogate calibration case returned **500** with `raise_server_exceptions=False`.
- `shasum -a 256` equivalent (`hashlib.sha256` over current bytes) — hashes tabulated above.

**Disposition:** do not accept U1 on this exact snapshot. Correct the escaped-ID serialization/validation path and add public regressions, then obtain a fresh review hash. All specifically requested final-repair checks otherwise passed.