# Reactive read-only monitor

Stdlib-only Python CLI for Reactive Lasna diagnostics and independent destination receipt/finality evidence. It does not deploy, sign, send, bridge, fund, or mutate any contract. No EnsembleLP Reactive contract address is currently configured; an empty `report` is therefore `UNAVAILABLE`, never a deployment success.

## Run

From the repository root:

```bash
python3 -m tools.reactive --run-root /path/to/private-runs network

python3 -m tools.reactive --run-root /path/to/private-runs subscriptions \
  --rc 0x00000000000000000000000000000000000000aa \
  --deployer 0x00000000000000000000000000000000000000bb \
  --origin-chain-id 1301 \
  --origin-contract 0x0000000000000000000000000000000000000001 \
  --topic0 0x6666666666666666666666666666666666666666666666666666666666666666 \
  --topic1 any --topic2 any --topic3 any

python3 -m tools.reactive --run-root /path/to/private-runs health \
  --rc 0x00000000000000000000000000000000000000aa

python3 -m tools.reactive --run-root /path/to/private-runs trace-reactive --tx 0x2222222222222222222222222222222222222222222222222222222222222222

python3 -m tools.reactive --run-root /path/to/private-runs trace-origin \
  --chain-id 1301 --tx 0x1111111111111111111111111111111111111111111111111111111111111111 \
  --log-index 0 --rc 0x00000000000000000000000000000000000000aa

python3 -m tools.reactive --run-root /path/to/private-runs decode-callback \
  --reactive-tx 0x2222222222222222222222222222222222222222222222222222222222222222 \
  --destination-chain-id 1301 \
  --recipient 0x0000000000000000000000000000000000000001 \
  --gas-limit 2500000 \
  --rc 0x00000000000000000000000000000000000000aa \
  --function-signature 'keepEpoch(address,address,uint64,bytes32,bytes32)'

python3 -m tools.reactive --run-root /path/to/private-runs destination \
  --chain-id 1301 --rpc-url https://sepolia.unichain.org \
  --tx 0x3333333333333333333333333333333333333333333333333333333333333333
```

`network` requires Lasna chain `5318007`, the Omni system contract, and the Unichain Sepolia `1301` callback proxy by default. Add `--require-lane CHAIN_ID:PROXY` for explicit additional/alternate required lanes. Origin policy is optional for individual diagnostics; once any policy field is supplied, the complete six-field filter is required: origin chain, contract, and exactly four topics. No omitted topic is silently replaced with `any`. All six fields must match an active RC-owned subscription. Inactive unrelated historical filters do not invalidate a separate exact active filter. Passing `--deployer` enables the deployer-EOA mistake check.

To use `trace-origin`, `trace-reactive`, or `decode-callback` in an accepting aggregate, also supply the same `--origin-contract`, `--topic0`, `--topic1`, `--topic2`, and `--topic3`; add `--origin-chain-id` for trace-reactive/decode (trace-origin uses its `--chain-id`). The abbreviated commands above without these options are diagnostics only. `expected_filter` is retained in each component and replayed against external aggregate policy. Observed events retain their emitter, chain, and actual topic vector, not a topic0-only projection.

The reference Cron100 policy is `[exact topic0, any, any, any]`. For the real Lasna cron emitter (`0x0000000000000000000000000000000000fffFfF`) the observed event has exactly two topics: topic0 plus the indexed block number (verified on chain 2026-12-02/03; the earlier one-topic text was wrong). For any other emitter with an all-wildcard policy the one-topic (no indexed argument) rule is unchanged. `any` is the Omni subscription sentinel, not a zero hash or an observed EVM topic. For another explicitly reviewed lane, indexed expectations can be exact 32-byte hashes; each exact indexed position must exist and match. Observed topics are 1–4 hashes and never contain `any`. This monitor deliberately treats the all-wildcard indexed policy as the no-indexed-argument Cron lane, not as a generic event-count wildcard.

Aggregate prior `result.json` files:

```bash
python3 -m tools.reactive --run-root /path/to/private-runs report \
  --input /path/to/network-run/result.json \
  --input /path/to/subscriptions-run/result.json \
  --input /path/to/health-run/result.json \
  --input /path/to/origin-run/result.json \
  --input /path/to/reactive-run/result.json \
  --input /path/to/decode-run/result.json \
  --input /path/to/destination-run/result.json \
  --expected-callback-recipient 0x0000000000000000000000000000000000000001 \
  --expected-request-key 0x7777777777777777777777777777777777777777777777777777777777777777 \
  --expected-origin-chain-id 1301 \
  --expected-origin-contract 0x0000000000000000000000000000000000000001 \
  --expected-topic0 0x6666666666666666666666666666666666666666666666666666666666666666 \
  --expected-topic1 any --expected-topic2 any --expected-topic3 any \
  --expected-callback-proxy 0x775c9b990ade401060b78d0e98684eef8d2466c1 \
  --max-callback-delay-blocks 100
```

An accepting aggregate requires the full origin chain/contract/four-topic filter plus destination callback proxy, callback recipient, and nonzero request key. Expected policy is supplied independently and replayed against raw evidence; it is never inferred only from the component being authenticated. Missing aggregate topic policy is `UNAVAILABLE`; malformed or partial individual policy is invalid input. Wrong or removed component policy fails closed. Zero observed request keys are malformed MCP evidence (`UNAVAILABLE`); zero expected or normalized stored keys are invalid input. Ordinary nonzero mismatch checks are unchanged.

For the actual Lasna-origin/Ethereum-Sepolia-destination lane, use origin chain `5318007`, destination chain `11155111`, the reviewed Ethereum callback proxy, and an explicit second-based policy such as `--max-callback-delay-seconds 10`. Cross-chain acceptance requires both the origin trace's `sourceTimestamp` and the destination receipt block's RPC `timestamp`; replay authenticates both values. The monitor subtracts timestamps only. It never subtracts block numbers across different chains. Missing timestamps or a missing seconds policy is `UNAVAILABLE`. Same-chain relations continue to use `--max-callback-delay-blocks`.

`decode-callback` requires exactly one of `--reactive-tx` or `--payload`, plus the destination chain, recipient, gas limit, RC, and exact keeper signature `keepEpoch(address,address,uint64,bytes32,bytes32)`. Payload-only decoding is a static diagnostic and cannot satisfy post-deployment aggregate authentication. Both numeric destination debt and the independent debt-clear observation are required; neither is inferred from the other.

Use `--human` before the subcommand to print the human summary instead of canonical JSON. Exit codes are `0` for `OK`/`WARN`, `1` for `FAIL`, `2` for invalid input/evidence, and `3` for `UNAVAILABLE`.

## Evidence and determinism

### Source receipt, block and finality binding (repair05)

Both `trace-origin.data.source_block_hash` and `trace-reactive.data.origin.block_hash` must be present and equal. Either missing hash, including both missing, is `UNAVAILABLE`; unequal hashes fail. They are authenticated to retained raw response bytes by hash verification and successful-result replay, not by trusting normalized JSON alone.

For acceptance, the raw origin diagnostic must additionally include `data.sourceEvidence`, and the Reactive diagnostic must include `data.origin.sourceEvidence` (snake-case `source_evidence` is also accepted). This is a strict local evidence envelope, not a claim that the live MCP server already supplies it. Live response compatibility and trustworthy acquisition remain unverified gates. The normalized envelope is retained as `source_evidence` in the corresponding locations:

    receipt: transaction_hash, block_hash, block_number, status, logs
    receipt.logs[]: log_index, contract, topics, transaction_hash,
                    block_hash, block_number, removed
    block: number, hash, timestamp
    latest: number, hash
    finalized: number, hash

All fields are required inside a supplied envelope; `block.timestamp` may be null only when it is not used for cross-chain latency. Missing whole envelopes are `UNAVAILABLE`, malformed envelopes are malformed evidence, and neither can accept. Receipt status must be successful; exactly one unremoved receipt log must bind the traced transaction, log index, block number/hash, emitter, and complete event-topic vector. The receipt block must match the canonical block. Source block numbers/timestamps must match the origin trace; the canonical source blocks from both traces must agree. Latest/finalized heads must be coherent, same-height hashes must agree, and the source receipt cannot be above finalized. Zero canonical source hashes fail. The existing destination receipt/block/reorg/finality checks remain separate and unchanged.

These envelopes remain `mcp-diagnostic` evidence. They are not new independent RPC reads, consensus proofs, authenticated deployments, or evidence that the Reactive execution transaction itself was finalized. A separately trusted live collector must authenticate both origin and Reactive execution receipts, canonical blocks/finality and deployed identities before any live acceptance. No new network or signing capability is introduced.

Every invocation creates a fresh `0700` run directory beneath `--run-root` (default `~/.cache/ensemblelp/reactive-monitor`). Files are `0600` and written by descriptor-safe atomic replacement. If any result, summary, or manifest replacement fails, rollback preserves the prior complete three-file bundle:

- `result.json`: canonical command output; no nondeterministic collection timestamps, random run IDs, floats, or local output paths. Authenticated chain block timestamps are explicit evidence fields.
- `summary.txt`: deterministic human summary.
- `manifest.json`: SHA-256 of the result and summary bytes.
- `evidence/NNNN-request.json`, `response.bin`, and `metadata.json`: raw request/response and bounded attempt metadata with sanitized endpoint URLs.

`report` rejects duplicate JSON keys, schema drift, floats, oversized integers, excessive nesting, unsafe paths, missing evidence, and any request/response/metadata SHA-256 mismatch. Component paths are normalized without resolving links, then opened from directory descriptors with no-follow semantics. Every parent, ancestor, evidence directory, and final file is checked; non-regular files and replacement-before-open races fail closed, and bytes are read from the validated descriptor. Its `source_hashes` bind the exact input `result.json` bytes. Retain the referenced input run directories with the aggregate report. MCP records are labelled `mcp-diagnostic`; direct receipt/block reads are separately labelled `json-rpc-independent`. MCP callback observations are not destination execution proof.

Live transport and offline replay share strict MCP metadata/process-status and JSON-RPC 2.0 response validators, including exact attempt order, response size, synthetic state, terminal success, and retry state. Ordered busy/429/503 failures remain authenticated when a later attempt succeeds; non-JSON HTTP error bodies are valid retry evidence, not terminal JSON responses. Contradictory head evidence such as `finalized > latest` is `UNAVAILABLE` and never sets `finalized=true`.

Offline aggregation is internal-consistency checking, not live provenance. Synthetic inputs stay `synthetic`. Any input labelled `live` makes the offline report `offline-internal-consistency` and `UNAVAILABLE`; relabelling and rehashing fixtures cannot produce `live OK`. The report's `live_acceptance` remains unavailable until separately trusted live collection and deployment authentication exists.

Live URLs must be HTTPS without userinfo, query strings, or fragments. Loopback, local, private, and other non-global IP literals are rejected. Rejected URLs are not echoed. MCP uses argument-array subprocesses with `shell=False`, a minimal environment, at most three attempts, bounded timeouts/backoff, and process-group cleanup on timeout. JSON-RPC permits only the required read methods and never sends a transaction.

## Synthetic verification

`--fixture FIXTURE.json` selects explicit synthetic transport doubles and labels every result `synthetic`. A fixture has this shape:

```json
{
  "schema_version": 1,
  "mcp": {
    "get_network_info": {"verdict": "OK_NETWORK", "data": {}},
    "list_subscriptions": {"verdict": "OK_SUBSCRIPTIONS", "data": {}},
    "get_rc_health": {"verdict": "OK_HEALTH", "data": {}},
    "trace_origin_event": {"verdict": "OK_TRACE", "data": {}},
    "trace_reactive_tx": {"verdict": "OK_TRACE", "data": {}},
    "decode_callback": {"verdict": "OK_DECODE", "data": {}}
  },
  "rpc": [
    {
      "url": "https://rpc.example",
      "method": "eth_chainId",
      "params": [],
      "response": {"jsonrpc": "2.0", "id": 1, "result": "0x515"}
    }
  ]
}
```

The abbreviated MCP objects above illustrate transport mapping only; command verdict tests use fully populated responses. RPC records match exact sanitized URL, method, and params. Synthetic `OK` is a test verdict, not live deployment authentication.

Run the complete suite:

```bash
python3 -m unittest discover -s tools/reactive/tests -v
```

The CLI end-to-end tests execute all seven component commands and the aggregate report twice for both healthy same-chain evidence and the Lasna `5318007` to Ethereum Sepolia `11155111` synthetic lane, comparing canonical report bytes, human summaries, and SHA-256. Repair05 adds actual subprocess CLI controls for each indexed subscription/event topic, partial policy, zero keys, missing source hashes, and receipt/log/block/finality conflicts; rehashed evidence and direct aggregate/schema paths are also exercised. Repair04 retains impossible HTTP-200/non-JSON `SERVER_BUSY`/`RPC_LIMIT_REACHED` rejection and actual CLI bounded-JSON tests that assert parser errors, not path-guard errors. Other tests cover debt, inactive/wrong filters, deployer EOA ownership, wrong chain/proxy/sender, duplicate/delayed/missing callbacks, destination reorgs and contradictory finality, secret URLs, valid MCP/RPC retry replay, timeouts, descendant cleanup, descriptor races, and atomic rollback. XChainWatcher-style relations, conditional callback non-atomicity, and XIR domain/delivery identity are explicit report checks. Bridge accounting and value conservation are `NOT_APPLICABLE`; no amounts are invented.

## Inputs required for a later live keeper authentication

- Deployed Lasna RC address and, optionally, its deployer EOA for the ownership-mistake check.
- Actual origin contract, origin chain, canonical event topic/filter fields, and required destination lane/proxy resolved fresh.
- Exact origin transaction hash/log index and Reactive transaction hash.
- Exact destination callback transaction hash and a non-secret HTTPS destination RPC URL supporting receipt, latest, and finalized block reads.
- Reviewed callback recipient, request key, and canonical keeper function signature for aggregate identity binding.
- Origin finality evidence/policy, authenticated origin and destination block timestamps for cross-chain relations, and an accepted block-delay or explicit second-delay policy.
- Separately trusted live collection and expected-deployment authentication; offline replay and CLI labels are not cryptographic provenance.
- Reviewed destination adapter identity and runtime authorization checks; this monitor can compare observed sender/proxy identities but cannot prove contract code or destination state transition semantics from a receipt alone.

## Live Reactive MCP compatibility (2026-12-03)

`list_subscriptions` verdict `OK_SUBSCRIBED` and `get_rc_health` verdict `HEALTHY` are accepted as the reviewed `OK_SUBSCRIPTIONS` / `OK_HEALTH` for those tools only; the live nested shapes (`chain: "Reactive Lasna (5318007)"`, `topic0: "0x<hash> (Cron100(uint256))"`, `account{debt,reserves,balance}`, `subscriptions{active}`, `revertRate{reverts}`) are normalized. The deployer-EOA check is **not** claimed when the live MCP does not return deployer subscriptions (`deployer_check: not-reported-by-mcp`, WARN). Tests use the retained raw MCP captures (`tools/reactive/tests/test_live_mcp_compat.py`). `trace-origin`, `trace-reactive` and `decode-callback` still require the strict source-evidence envelope that the live MCP does not provide, so they remain `UNAVAILABLE` for live acceptance; this monitor still cannot produce live acceptance by itself.
