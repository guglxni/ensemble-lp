# Forecast studio and testnet research

Open the live epoch to edit a five-bin distribution. The contour profile shows the local draft. The hook state, clock and recent events are read from the selected chain. In Research, the replay controls combine Alice and Bob’s retained reveals at a chosen weight and recompute three scores against the finalized observation. The log skill uses a uniform reference. The Brier and ranked probability scores average categorical losses over measured tick time. These three proof-of-concept epochs are too small for an investment-performance study.

The replay also scores three fixed forecasts per epoch: uniform, equal curator weights, and an equal pool shrunk 25% toward uniform. The walk-forward evaluator admits trailing occupancy only from the same chain, hook, pool and grid with a finalized label available strictly before the new commitment cutoff. It adds one pseudo-second per bin. The retained runs lack a timestamp for when finality was observed and give one window per series, so the trailing row is unavailable. A chronological holdout across many comparable windows and costed LP positions is still required for a performance study.

The receipt replay independently joins archived `Swap` events and hook dwell intervals and reproduces the recorded occupancy. It sums execution gas charges from opening through unwind, with L1 receipt charges shown separately for applicable lanes. Nine early Unichain receipts have a different archived block hash than the finality record. The report excludes those transactions from cost measurements and shows 8/17 coverage. The matched swaps and close still reproduce the epoch. ETH/USD at the Ethereum archive's close block is a reference mark. Net LP return remains unavailable for the mock assets.

```bash
node frontend/scripts/sync-epoch-replay.mjs --check
python3 -m tools.research_returns path/to/marked-study.json
python3 -m tools.testnet_live.funding
```

The offline return tool takes a `sourceRevision` and `numeraire` plus ordered `windows` with `start`, `end`, `postFlowNav` and `preFlowNav`. Optional `swaps` carry an `identity`, `horizonSeconds`, signed atomic `amounts`, `decimals` and later `marks`. Submit decimal amounts and values as strings. Missing marks and NAV are `null`. Use independently sourced valuations and the [implementation guide](agents/NEXT-ENHANCEMENTS-CODING-GUIDE.md) to assemble a study.

## What can be checked

| Surface | Operation | Evidence boundary |
|---|---|---|
| Reactive and Unichain | Inspect the v1 close and finalize transactions on the deployments page | [Ethereum v1 epoch 5](../deployments/reactive/ethereum-callback-proof.json) has two finalized Lasna requests matched to successful finalized destination receipts. Unichain v1 also recorded both destination transitions. Lasna result posting is unverified. The open-roster judge hooks use different addresses. |
| Ink and Arbitrum | Read the chain ID, finalized head, and gross transfers of [canonical test USDC](https://developers.circle.com/stablecoins/usdc-contract-addresses#testnet) in the last 100 finalized blocks | Transfer volume excludes minting, burning and self-transfers. It measures activity across the token contract. The core runner also has an Arbitrum Sepolia configuration. |
| Chainlink | Read ETH/USD on Ethereum Sepolia at a finalized block, including feed precision and round timestamp | The display rejects incomplete, nonpositive, future and older-than-24-hour readings. The mock pool tokens have no USD marks. |
| Circle | Query the standard USDC transfer minimum from Unichain domain 10 to Arbitrum domain 3 | The provider fee schedule is separate from execution, gas and any forwarding fee. |
| Across | Read the testnet catalogue for Base Sepolia to Arbitrum Sepolia | A listed pair still needs an executable, unexpired quote. Testnet fills and refunds have different service guarantees. |
| Flaunch | Count NFT issuance from the pinned Base Sepolia v1.3 collection in the last 100 finalized blocks | This counts creation events for that collection only. Revenue requires a distinct claim and receiver receipt. |

Use **Read source** to query each provider. A failed read renders an unavailable state. Each successful response includes the observation or block reference. The read controls run independently of wallet signing. [Unichain callback record](../verification/HOOK-10-REACTIVE-PROOF-UNICHAIN.md), [Arbitrum registry](https://developers.uniswap.org/docs/protocols/v4/deployments), [Ink network](https://docs.inkonchain.com/general/network-information), [Chainlink feed](https://docs.chain.link/data-feeds/api-reference), [Circle fees](https://developers.circle.com/api-reference/cctp/all/get-burn-usdc-fees), [Across testnets](https://exclusive.docs.across.to/chains-and-contracts), [Flaunch deployments](https://github.com/flayerlabs/flaunchgg-contracts/blob/main/README.md)

## Release status, 2026-12-05

The retained Ethereum, Base and Unichain runs contain 90 finalized core receipts. Their three epoch witnesses can be rebuilt from the repository. The observatory queries testnet providers on demand. The experimental contracts have local checks, with public research-contract deployments, Brevis proofs, operator votes, cohort decryption, fee claims and reconciled transfers still pending. The three test epochs support scoring demonstrations. A costed LP performance study still needs position, fee, cash-flow, price and gas history.

The epoch witnesses were checked against finalized RPC data on Ethereum Sepolia at block 12,258,351, Base Sepolia at block 66,592,137 and Unichain Sepolia at block 69,387,927. For the current hosted build, `/release.json` identifies the source commit and the Azure smoke check below verifies what public ingress is serving. The wallet demo requires a connected testnet wallet for signed actions.

The current local run passed 408 Forge tests, 148 frontend tests, two bridge reconciliation tests, 83 backend tests, 98 lane tests, 161 Reactive monitor tests and 77 helper tests. A separate offline check verified the core demo’s 33 receipts and 55 readbacks. Rebuilding the historical vault’s reviewed 128-file compiler input verified both archived runs, each with 75 receipts and 791 readbacks. The legacy suites remain open on the release checkout: the vault verifier compares an exact historical source set, the mutation report references a different evidence-file hash, and the environment disallows the Anvil loopback listener.

## Deploying the research contracts

The following contracts are experimental, isolated from the hook, router and vault. The studio only displays a deployment after its direct creation transaction, runtime and finalized block have been checked and its record has been included in a build.

| Script entry point | Public inputs | Acceptance |
|---|---|---|
| `deployProof()` | `BREVIS_REQUEST`, `CIRCUIT_VK`, `EPOCH_TASK` | The designated provider authenticated the pinned circuit and supplied the ABI-encoded task and result. Confirm that the provider and circuit implement the required source/destination pair and authenticated public inputs. A fixture or operator signature cannot establish this. |
| `deployBallot()` | `ALLOCATION_MANAGER`, `AVS_ADDRESS`, `OPERATOR_SET_ID`, `EPOCH_TASK`, `VOTING_DEADLINE` | An existing set with 3–32 distinct registered members. The constructor freezes its membership. Each operator independently verifies the receipt and submits `attest(task,result)` before expiry. The threshold is strictly greater than two thirds by member count. This experiment makes no stake-weighted or slashing claim. |
| `deployCohort()` | `COFHE_TASK_MANAGER`, `EPOCH_IDENTITY`, `CURATOR_ADDRESSES` (comma-separated), `SUBMISSION_DEADLINE` | Verify the deployed CoFHE generation supports batch input verification and the task ABI in the contract. The cohort is fixed at 3–32. Each member submits a batch proof for five encrypted uint8s in zone zero. Allocate 95 points, with one additional point per bin reserved by the host. Invalid sums contribute a uniform vector under encryption. After the deadline and full participation, `publish()` releases only five aggregate handles. Divide decrypted sums by 100 times cohort size. Missing members prevent release. Use a disjoint cohort per study and account for participant collusion before using private data. |
| `deployTreasury()` | `TREASURY_OPERATOR`, `DESTINATION_RECEIVER`, `SOURCE_USDC`, `DESTINATION_USDC`, `TOKEN_MESSENGER_V2`, `SPOKE_POOL` | Base Sepolia to Arbitrum Sepolia only. The operator approves the canary for canonical test USDC. One operation ID is shared by both rails. Each operation is limited to one USDC and the contract lifetime budget is five. A source receipt only proves initiation. |
| `deployRevenue()` | `RESEARCH_BUDGET`, `REVENUE_TOKEN` | Choose the Base Sepolia research receiver as the recipient of an authorized Flaunch fee split. Match an actual fee claim to the received ETH or token. Anyone may forward the balance only to the immutable research budget. Direct donations require separate attribution. |

For each named provider or source token accepted by the deployment script, supply its public runtime hash in the matching `<NAME>_CODEHASH` variable. Verify proxy implementations, the Flaunch fee asset and the destination token independently against provider records. Set `RESEARCH_CHAIN_ID` to the intended testnet and use absolute Unix timestamps. Resolve the CoFHE TaskManager generation through its documented address book. Sepolia-domain support varies across proof providers. At review time the current Brevis coprocessor registry documented an Ethereum-mainnet to Arbitrum-mainnet pair. A compatible public testnet pair and a compiled, independently reviewed circuit are still needed to produce an EnsembleLP proof. The provider docs distinguish legacy deployments. [Brevis networks](https://coprocessor-docs.brevis.network/developer-resources/contract-addresses-and-rpc-endpoints), [EigenLayer contracts](https://github.com/Layr-Labs/eigenlayer-contracts), [CoFHE host ABI](https://github.com/FhenixProtocol/cofhe-contracts/blob/master/contracts/ICofhe.sol)

From the repository root, recompute the retained witness, then repeat with a public finalized read before using its task digest. Each witness binds chain, hook, pool, epoch, config, block hash, transaction and log index. The result is the Keccak digest of the non-indexed EpochScored event data. A circuit must constrain the entire identity and event encoding, including config provenance. The witness by itself is input to a proof or ballot.

```bash
node frontend/scripts/epoch-witness.mjs unichain-sepolia
node frontend/scripts/epoch-witness.mjs unichain-sepolia --live
cd protocol
forge test --match-path 'test/research/*.t.sol'
forge script script/DeployResearch.s.sol:DeployResearch --sig 'deployCohort()' --rpc-url "$TESTNET_RPC"
```

For a live transaction run the same Forge script with the configured testnet signer and `--broadcast`. The registrar below expects the hash of the direct creation transaction. It verifies the canonical block, receipt, full constructor bytecode, canonical ABI arguments and compiled runtime. Only compiler-reported immutable ranges may differ in the runtime. The record includes the decoded constructor arguments. Check the deployment constructor arguments against the intended study before publishing the record.

```bash
node frontend/scripts/register-research.mjs 421614 ConfidentialForecast "$CREATION_TX"
npm --prefix frontend run build
```

### Operator and cohort transactions

After registering a contract, the operator tool produces calldata for a wallet and simulates it against the latest chain state. For an EigenLayer operator, it recomputes the epoch witness against the source RPC, checks the registered task, then simulates a vote from the named wallet. For a CoFHE participant, supply a JSON envelope with `chainId` (number), `sender`, `epochIdentity`, `inputs` and `proof`. Generate the five inputs and batch proof with the supported CoFHE client for that wallet and host chain. Each input has a string `ctHash`, `utype: 2` and `securityZone: 0`. The envelope contains ciphertext handles and the batch signature. The CLI checks identity, chain, runtime and types, and the host simulates verification of the proof. The publish operation becomes available after the entire cohort submits and the deadline elapses. The wallet must separately sign and submit the returned transaction on the specified network. An estimate proves simulation only.

```bash
node frontend/scripts/prepare-operator.mjs "$CHAIN" "$BALLOT" "$OPERATOR" attest unichain-sepolia
node frontend/scripts/prepare-operator.mjs "$CHAIN" "$COHORT" "$CURATOR" submit encrypted-batch.json
node frontend/scripts/prepare-operator.mjs "$CHAIN" "$COHORT" "$CURATOR" publish
```

### Treasury reconciliation

The observatory exposes a separate standard fee read for the Base-to-Arbitrum canary. `node frontend/scripts/prepare-treasury.mjs INTENT.json` prepares unsent calldata after binding the route and units. Set `rail`, `operation`, `amount`, `treasury`, `operator`, `receiver` and `chainTimestamp`. For Circle supply `maxFee` from the Base-to-Arbitrum standard quote in atomic USDC. For Across supply a provider quote's direct SpokePool transaction as `quote` with `chainId`, `to`, `value` and `data`. The helper validates the pair and recipient and passes the quoted relayer and absolute exclusivity deadline through `depositQuoted`. Simulate against the registered treasury and verify the operator, balance, cap and approved allowance before signing. Quotes whose execution requires a different contract need a separate reviewed adapter.

For a Circle burn, pin the destination domain and recipient, read the source MessageSent event, obtain the corresponding message and attestation, submit to the destination MessageTransmitter if needed, then reconcile the received canonical USDC and consumed nonce. For Across, use the source deposit ID and exact quoted route to match a destination fill with the expected recipient, output token and amount. Match refunds independently on the origin. Keep the operation in flight until finalized events support a terminal result. Until then its funds are unavailable for reuse. The canary enforces source initiation and caps. Destination settlement and refund processing require provider evidence.

With a registered Base Sepolia treasury and both transaction hashes, verify a delivered canary directly. The reader checks finality on both chains, the registered treasury runtime, the source operation and the pinned destination provider and token. For Across it compares the relay identity, executed terms and delivered USDC. For Circle it correlates the source burn with Circle’s transaction-indexed attestation, the destination transmitter event and the USDC mint. Keep the output alongside the operation journal. An unfilled or refunded operation needs its own evidence and cannot pass this delivery check. [Across deployment registry](https://github.com/across-protocol/contracts/blob/master/broadcast/deployed-addresses.json), [Across event ABI](https://github.com/across-protocol/contracts/blob/master/contracts/interfaces/V3SpokePoolInterface.sol), [Circle testnet registry](https://github.com/circlefin/cctp-go/blob/main/chains.go), [Circle message layout](https://developers.circle.com/cctp/technical-guide)

```bash
node frontend/scripts/treasury-receipt.mjs "$TREASURY" "$ORIGIN_TX" "$DESTINATION_TX"
```

### Azure release

The deployment script builds a Git archive of the selected commit in Azure Container Registry and waits for public ingress to serve that revision. Its smoke check reads the frontend module and stylesheet, wallet-mode health and the published judge and research guides. Run it from the committed release checkout. The deployment status is only established when this check passes.

```bash
RG=rg-ensemblelp-demo LOCATION=centralindia ./infra/azure/deploy.sh
```

The [implementation plan](agents/RESEARCH-STACK-IMPLEMENTATION-PLAN.md) covers the larger study, including walk-forward evaluation, LP costs, benchmark choices and outstanding production conditions.
