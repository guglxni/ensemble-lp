---
document: ensemble-lp-local-api-contract
version: 1.0.0
state: frozen for U1/U2 walking skeleton; local synthetic only
---

# Local API contract — forecast and evidence walking skeleton

This is the producer/consumer freeze for the first implementation unit. It is deliberately smaller than the future on-chain interface in [../CONTRACTS.md](../CONTRACTS.md). It does not define a blockchain ABI, a commitment, a wallet intent or a liquidity transaction.

## 1. Transport and conventions

- Base path: `/api/v1`.
- JSON only; UTF-8; request and response field names use `snake_case`.
- All probabilities, weights and scores are **decimal strings**, never IEEE JSON numbers. This preserves exact wire values and avoids JavaScript precision loss.
- Five bins are always ordered `far-below`, `below`, `center`, `above`, `far-above`.
- `null` means unavailable/not applicable. It never means zero, success or an empty measurement.
- Errors use HTTP `400` for domain validation, `404` for an unknown fixture, and `500` only for an unexpected server failure. No error response contains a secret or stack trace.
- The service has no authentication in the local slice and binds only to loopback in the documented development command. It must not be exposed as a public service without a new security design.

## 2. Shared objects

### `BinId`

Exactly one of:

```text
far-below | below | center | above | far-above
```

### `ForecastInput`

| Field | Type | Required rule |
|---|---|---|
| `curator_id` | string | Nonempty, case-sensitive, unique within the request; demo uses `alice` and `bob` |
| `q` | string[5] | Each value is finite, nonnegative, at least `0.000001`, at most 18 fractional digits, and the vector sums exactly to `1` |
| `weight` | string | Finite, positive, at most 18 fractional digits; all request weights sum exactly to `1` |

The server does not silently normalize a malformed vector. A future UI normalization control must first display the exact replacement and require a new preview request.

### `ExecutionState`

Always returned by forecast preview and demo responses:

| Field | Value in this slice | Meaning |
|---|---|---|
| `allocation_status` | `NOT_ATTEMPTED` | No v4 allocation was attempted |
| `transaction_hash` | `null` | No transaction exists |
| `observation_status` | `NOT_STARTED` | No protocol observation origin exists |
| `economics_status` | `UNAVAILABLE` | No actual NAV, fee, benchmark or return is known |
| `actual_positions` | `[]` | No actual position record is being claimed |
| `actual_liquidity` | `[]` | No actual liquidity record is being claimed |

These are not alternative protocol lifecycle phases. The six protocol phases remain `IDLE`, `COMMIT`, `REVEAL`, `ACTIVE`, `CLOSING`, `FINALIZED` in the canonical specification.

### `EvidenceMeta`

| Field | Type | Meaning |
|---|---|---|
| `source` | `SYNTHETIC` | Declares the evidence class |
| `algorithm` | string | Versioned local algorithm identifier |
| `digest_algorithm` | `SHA-256` | Digest used for the local preview record |
| `preview_digest` | string | SHA-256 of canonical request JSON; canonicalization sorts object keys, uses compact separators and ASCII JSON escaping so decoded strings (including escaped surrogate code points) remain JSON-safe; not a chain commitment |
| `not_chain_commitment` | `true` | Prevents accidental interpretation as an on-chain hash |
| `fixture_id` | string or `null` | Canonical fixture identity when applicable |

## 3. Endpoints

### `GET /api/v1/health`

Response `200`:

```json
{
  "service": "ensemblelp-local-api",
  "version": "0.1.0",
  "mode": "SYNTHETIC_ONLY",
  "chain_effects": false,
  "status": "ok"
}
```

`status: ok` means the HTTP process is alive, not that a pool, oracle, wallet or protocol is healthy.

### `GET /api/v1/demo`

Returns the canonical fixture and derived examples. The response contains:

| Field | Contents |
|---|---|
| `fixture` | Original fixture fields, including `schema_version`, `kind`, `bins`, Alice/Bob vectors, prior weights, observed math-example outcome, `eta`, `tau`, `loss_cap_D` |
| `initial_preview` | A `ForecastPreviewResponse` for Alice initial + Bob |
| `changed_preview` | A `ForecastPreviewResponse` for Alice deliberate change + Bob |
| `calibration` | Relative log scores, losses, updated weights and the observed math-example outcome |
| `observation_example` | Synthetic-only explanation and the five outcome values; no protocol interval receipt |
| `capabilities` | Named local capabilities and closed integration gates |

The endpoint is deterministic. It does not read live market data or mutate a database.

### `POST /api/v1/forecast/preview`

Request:

```json
{
  "schema_version": 1,
  "forecasts": [
    {"curator_id": "alice", "q": ["0.10", "0.15", "0.50", "0.15", "0.10"], "weight": "0.50"},
    {"curator_id": "bob", "q": ["0.10", "0.10", "0.20", "0.25", "0.35"], "weight": "0.50"}
  ]
}
```

Response `200`:

```json
{
  "schema_version": 1,
  "status": "COMPUTED_SYNTHETIC_TARGET",
  "bins": ["far-below", "below", "center", "above", "far-above"],
  "aggregate_q": ["0.10", "0.125", "0.35", "0.20", "0.225"],
  "aggregate_q_wad": ["100000000000000000", "125000000000000000", "350000000000000000", "200000000000000000", "225000000000000000"],
  "forecasts": [
    {"curator_id": "alice", "q": ["0.10", "0.15", "0.50", "0.15", "0.10"], "weight": "0.50"},
    {"curator_id": "bob", "q": ["0.10", "0.10", "0.20", "0.25", "0.35"], "weight": "0.50"}
  ],
  "execution": {
    "allocation_status": "NOT_ATTEMPTED",
    "transaction_hash": null,
    "observation_status": "NOT_STARTED",
    "economics_status": "UNAVAILABLE",
    "actual_positions": [],
    "actual_liquidity": []
  },
  "evidence": {
    "source": "SYNTHETIC",
    "algorithm": "weighted-occupancy-v1",
    "digest_algorithm": "SHA-256",
    "preview_digest": "<64 lowercase hex characters>",
    "not_chain_commitment": true,
    "fixture_id": null
  },
  "notice": "Computed synthetic target; not a transaction, position, observation or economic result."
}
```

`aggregate_q_wad` is the exact integer WAD representation using deterministic largest-remainder apportionment. Its entries sum to `1000000000000000000`. `aggregate_q` is the canonical decimal rendering of those WAD entries, trimmed of trailing zeroes. The server must not return a rounded vector whose WAD sum differs from one.

For the local digest, canonical request JSON is equivalent to Python `json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)` encoded as UTF-8. ASCII escaping is deterministic and handles every decoded JSON string without raw-surrogate encoding failures; it does not rewrite the curator ID or make the digest a chain commitment. JSON responses use the same safe escaping rule, and clients parse the JSON rather than comparing raw Unicode bytes.

### `POST /api/v1/calibration/preview`

Request:

```json
{
  "schema_version": 1,
  "predictions": [
    {"curator_id": "alice", "q": ["0.10", "0.20", "0.40", "0.20", "0.10"]},
    {"curator_id": "bob", "q": ["0.10", "0.10", "0.20", "0.25", "0.35"]}
  ],
  "observed": ["0.05", "0.15", "0.40", "0.25", "0.15"],
  "reference": ["0.20", "0.20", "0.20", "0.20", "0.20"],
  "prior_weights": ["0.50", "0.50"],
  "eta": "0.20",
  "tau": "0.01",
  "loss_cap": "2"
}
```

Response includes `scores_relative_nats`, `losses`, `updated_weights`, `observed`, `reference`, and an evidence object with `source: SYNTHETIC` and `algorithm: relative-log-hedge-v1`. Scores are natural-log diagnostics, not yield or currency. Missing observations are not accepted by this endpoint; a separate future observation state must represent them as unavailable rather than passing zeroes here.

`reference` is the score's supplied `q0`. The local endpoint intentionally accepts any valid positive five-bin probability vector, including nonuniform vectors, whose entries sum exactly to `1`; it evaluates the relative log score against that vector and preserves it in the response. The canonical fixture and normative example above use uniform `q0 = [0.2, 0.2, 0.2, 0.2, 0.2]`. A nonuniform reference is a synthetic scoring input, not market evidence.

The update uses ordered cumulative-boundary WAD allocation. If any positive roster member rounds to zero WAD, the endpoint fails closed instead of donating a unit from another member. A member at exactly one WAD unit remains valid. This failure returns HTTP `400`:

```json
{
  "error": {
    "code": "CALIBRATION_ROUNDING_FAILURE",
    "message": "rounded roster weight vanished; epoch requires failure",
    "fields": ["request"]
  }
}
```

The root path `request` is intentional: rounding is an epoch-level representability failure, not a malformed value at one request field.

## 4. Error envelope

All expected validation failures use:

```json
{
  "error": {
    "code": "INVALID_FORECAST",
    "message": "q must contain exactly five bins",
    "fields": ["forecasts.0.q"]
  }
}
```

Allowed codes for this slice: `INVALID_JSON`, `INVALID_SCHEMA`, `INVALID_FORECAST`, `DUPLICATE_CURATOR`, `INVALID_WEIGHT`, `INVALID_OBSERVATION`, `CALIBRATION_ROUNDING_FAILURE`, `FIXTURE_NOT_FOUND`. The client displays the message and field path; it does not replace a server error with a success-looking fallback.

## 5. Frontend consumption rules

1. Render `aggregate_q` only as **target occupancy probability mass**.
2. Render `execution` independently; never infer allocation from a successful preview response.
3. Render `evidence.source` beside every derived chart or score.
4. Treat `null` and empty actual arrays as “not available,” not numeric zero.
5. Preserve the last successful response while an edit is dirty, but label it **STALE — preview not rerun**.
6. Use the exact response digest for copy/download; never calculate a new client digest and present it as the server receipt.
7. Do not add wallet, swap, deposit, withdraw, “live APY,” “profit,” or “verified on-chain” controls to this contract.

## 6. Change control

Any field addition, rename, unit change or status change requires:

1. Update this document and [../FRONTEND-BACKEND-MAPPING.md](../FRONTEND-BACKEND-MAPPING.md).
2. Add a failing backend and frontend compatibility test.
3. Re-review the exact changed schema before dependent units consume it.
4. Regenerate the evidence manifest and rerun the integrated gates.

The future Solidity structures in `docs/CONTRACTS.md` are not imported into this local HTTP schema by name alone. A real adapter requires its own reviewed translation and protocol tests.
