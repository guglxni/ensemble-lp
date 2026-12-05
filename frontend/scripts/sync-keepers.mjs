#!/usr/bin/env node
// Reads real Reactive keeper summaries. Does not invent a keeper for a chain that has no record.
//
//   node scripts/sync-keepers.mjs
//   ENSEMBLELP_REACTIVE_ROOT=/path/to/deployments/reactive node scripts/sync-keepers.mjs --check
import { existsSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
export const FRONTEND_ROOT = resolve(HERE, '..');
export const OUTPUT = join(FRONTEND_ROOT, 'src', 'live', 'keepers.generated.ts');
const ADDRESS = /^0x[0-9a-fA-F]{40}$/;
const EXPLORER_CHAIN = {
  'https://sepolia.etherscan.io': 11155111,
  'https://sepolia.basescan.org': 84532,
  'https://sepolia.uniscan.xyz': 1301,
};
const LANE_CHAIN = {
  'ethereum-sepolia': 11155111,
  'base-sepolia': 84532,
  'unichain-sepolia': 1301,
};
const TX = /^0x[0-9a-fA-F]{64}$/;
const ETHEREUM_RUN = 'proof-eth-canonical';
const ETHEREUM_PROOF = 'ethereum-callback-proof.json';

function reactiveRoot() {
  return resolve(process.env.ENSEMBLELP_REACTIVE_ROOT ?? join(FRONTEND_ROOT, '..', 'deployments', 'reactive'));
}

function walkSummaries(dir, out = []) {
  if (!existsSync(dir)) return out;
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
    if (name === ETHEREUM_RUN || name === 'proof-eth') continue;
    if (statSync(path).isDirectory()) walkSummaries(path, out);
    else if (name === 'summary.json') out.push(path);
  }
  return out;
}

function chainOf(json) {
  const events = json.keeper?.destinationEvents ?? [];
  const requests = json.keeper?.rcRequests ?? [];
  const fromEvent = events.find((event) => Number.isInteger(event?.rcRequest?.destinationChainId))?.rcRequest.destinationChainId;
  if (Number.isInteger(fromEvent)) return fromEvent;
  const fromRequest = requests.find((request) => Number.isInteger(request?.destinationChainId))?.destinationChainId;
  if (Number.isInteger(fromRequest)) return fromRequest;
  const explorer = typeof json.explorers?.lane === 'string' ? json.explorers.lane.replace(/\/$/, '') : '';
  return EXPLORER_CHAIN[explorer] ?? null;
}

/** Judge keeper from judge-hooks/summary.json. One paused RC, one adapter per open-roster lane. */
export function collectJudge(root) {
  const path = join(root, 'judge-hooks', 'summary.json');
  if (!existsSync(path)) return [];
  const json = JSON.parse(readFileSync(path, 'utf8'));
  if (typeof json.rc !== 'string' || !ADDRESS.test(json.rc) || !json.adapters || typeof json.adapters !== 'object') return [];
  const paused = typeof json.pauseTx === 'string' && TX.test(json.pauseTx);
  const records = [];
  for (const [slug, adapter] of Object.entries(json.adapters)) {
    const chainId = LANE_CHAIN[slug];
    if (!chainId || !adapter || typeof adapter !== 'object') continue;
    if (typeof adapter.address !== 'string' || !ADDRESS.test(adapter.address)) continue;
    if (typeof adapter.hook !== 'string' || !ADDRESS.test(adapter.hook)) continue;
    records.push({
      chainId,
      hook: adapter.hook,
      adapter: adapter.address,
      rc: json.rc,
      epoch: Number.isInteger(adapter.epoch) ? adapter.epoch : null,
      paused,
      source: relative(root, path),
    });
  }
  return records.sort((a, b) => a.chainId - b.chainId);
}

export function readProof(json, verify, chainId, source) {
  const { epoch, keeper } = json.reactive ?? {};
  const hook = json.env?.LIVE_HOOK;
  if (json.chainId !== chainId || !ADDRESS.test(hook) || !Number.isSafeInteger(epoch?.epoch)) return [];
  if (json.reactive?.fallback || json.txs?.some((tx) => tx.stage?.startsWith('fallback-'))) return [];
  const same = (a, b) => typeof a === 'string' && typeof b === 'string' && a.toLowerCase() === b.toLowerCase();
  const matchesEpoch = (entry) => entry?.epoch === epoch.epoch && same(entry.hook, hook)
    && TX.test(epoch.configHash) && same(entry.expectedConfigHash, epoch.configHash);
  const readback = keeper?.finalReadback;
  if (readback?.state?.phase !== 5 || readback.state.epoch !== epoch.epoch
    || !same(readback.state.configHash, epoch.configHash)) return [];
  const proofEvent = (action, priorPhase, resultingPhase) => keeper?.destinationEvents?.find((event) => {
    const request = event.rcRequest;
    return event.event === 'EpochKeepApplied' && event.action === action && matchesEpoch(event)
      && event.priorPhase === priorPhase && event.resultingPhase === resultingPhase
      && event.status === '0x1' && TX.test(event.transactionHash) && TX.test(event.requestKey)
      && ADDRESS.test(keeper.readback?.adapter?._SERVICE_PROVIDER)
      && same(event.to, keeper.readback.adapter._SERVICE_PROVIDER)
      && readback.adapterConsumed?.[event.requestKey] === 'true'
      && matchesEpoch(request) && request.destinationChainId === chainId
      && ADDRESS.test(keeper.adapter?.address) && same(request.callback, keeper.adapter.address)
      && same(request.requestKey, event.requestKey) && TX.test(request.transactionHash)
      && keeper.rcRequests?.some((item) => same(item.transactionHash, request.transactionHash)
        && same(item.requestKey, request.requestKey));
  });
  const close = proofEvent('REQUEST_CLOSE', 'ACTIVE', 'CLOSING');
  const finalize = proofEvent('FINALIZE_MANUAL', 'CLOSING', 'FINALIZED');
  if (!close || !finalize || close.blockNumber >= finalize.blockNumber || same(close.requestKey, finalize.requestKey)) return [];
  if (chainId === LANE_CHAIN['ethereum-sepolia']) {
    const confirmed = (hash, chain, stage, blockHash) => verify.transactions?.some((tx) =>
      same(tx.hash, hash) && tx.chain === chain && tx.stage === stage && tx.status === 'SUCCESS' && tx.finalized === true
      && (blockHash === undefined || same(tx.blockHash, blockHash)));
    if (verify?.chainId !== chainId || verify.lasnaChainId !== 5318007 || verify.phase !== 'FINALIZED'
      || !confirmed(close.transactionHash, 'lane', 'callback-REQUEST_CLOSE', close.blockHash)
      || !confirmed(finalize.transactionHash, 'lane', 'callback-FINALIZE_MANUAL', finalize.blockHash)
      || !confirmed(close.rcRequest.transactionHash, 'lasna', 'callback-request')
      || !confirmed(finalize.rcRequest.transactionHash, 'lasna', 'callback-request')) return [];
  }
  return [{
    chainId,
    hook,
    epoch: epoch.epoch,
    closeTx: close.transactionHash,
    finalizeTx: finalize.transactionHash,
    attested: false,
    source,
  }];
}

/** Keep the archived Unichain destination receipts and require finality verification for the Ethereum run. */
export function collectV1Proof(root) {
  const proofs = [];
  const ethereum = join(root, ETHEREUM_PROOF);
  const unichain = join(root, 'proof-uni', 'state.json');
  if (existsSync(ethereum)) {
    const { state, verification } = JSON.parse(readFileSync(ethereum, 'utf8'));
    proofs.push(...readProof(state, verification, LANE_CHAIN['ethereum-sepolia'], ETHEREUM_PROOF));
  }
  if (existsSync(unichain)) {
    proofs.push(...readProof(JSON.parse(readFileSync(unichain, 'utf8')), null,
      LANE_CHAIN['unichain-sepolia'], relative(root, unichain)));
  }
  return proofs;
}

function retainEthereumProof(root) {
  const state = JSON.parse(readFileSync(join(root, ETHEREUM_RUN, 'state.json'), 'utf8'));
  const verification = JSON.parse(readFileSync(join(root, ETHEREUM_RUN, 'callback-verify.json'), 'utf8'));
  const [proof] = readProof(state, verification, LANE_CHAIN['ethereum-sepolia'], ETHEREUM_PROOF);
  if (!proof) throw new Error('Both Ethereum callbacks and their Lasna requests must be finalized before retaining the proof');
  const { epoch, keeper } = state.reactive;
  const events = keeper.destinationEvents.filter(({ transactionHash }) =>
    transactionHash === proof.closeTx || transactionHash === proof.finalizeTx);
  const requests = events.map(({ rcRequest }) => rcRequest);
  const { phase, epoch: finalEpoch, configHash } = keeper.finalReadback.state;
  const retained = {
    state: {
      chainId: proof.chainId,
      env: { LIVE_HOOK: proof.hook },
      reactive: {
        epoch: { epoch: epoch.epoch, configHash: epoch.configHash },
        keeper: {
          rc: { address: keeper.rc.address },
          adapter: { address: keeper.adapter.address },
          ...(keeper.pause && { pause: {
            block: keeper.pause.block,
            subscribedAfter: keeper.pause.subscribedAfter,
            transaction: keeper.pause.transaction,
          } }),
          readback: { adapter: { _SERVICE_PROVIDER: keeper.readback.adapter._SERVICE_PROVIDER } },
          destinationEvents: events,
          rcRequests: requests,
          finalReadback: {
            state: { phase, epoch: finalEpoch, configHash },
            adapterConsumed: Object.fromEntries(events.map(({ requestKey }) => [requestKey, 'true'])),
          },
        },
      },
    },
    verification,
  };
  writeFileSync(join(root, ETHEREUM_PROOF), JSON.stringify(retained, null, 2) + '\n');
}

export function collect(root = reactiveRoot()) {
  const found = [];
  for (const path of walkSummaries(root)) {
    const json = JSON.parse(readFileSync(path, 'utf8'));
    const adapter = json.keeper?.adapter?.address;
    const rc = json.keeper?.rc?.address;
    const hook = typeof json.hook === 'string' ? json.hook : json.epoch?.hook;
    if (typeof adapter !== 'string' || !ADDRESS.test(adapter)) continue;
    if (typeof rc !== 'string' || !ADDRESS.test(rc)) continue;
    if (typeof hook !== 'string' || !ADDRESS.test(hook)) continue;
    const chainId = chainOf(json);
    if (!Number.isInteger(chainId)) continue;
    const transactions = Array.isArray(json.transactions) ? json.transactions : [];
    found.push({
      chainId,
      hook,
      adapter,
      rc,
      epoch: Number.isInteger(json.epoch?.epoch) ? json.epoch.epoch : null,
      paused: transactions.some((tx) => tx?.stage === 'pause-rc'),
      laneExplorer: typeof json.explorers?.lane === 'string' ? json.explorers.lane : null,
      lasnaExplorer: typeof json.explorers?.lasna === 'string' ? json.explorers.lasna : null,
      source: relative(root, path),
    });
  }
  const byChain = new Map();
  for (const record of found) {
    const current = byChain.get(record.chainId);
    if (!current || (record.epoch ?? -1) > (current.epoch ?? -1) || ((record.epoch ?? -1) === (current.epoch ?? -1) && record.source > current.source)) {
      byChain.set(record.chainId, record);
    }
  }
  return [...byChain.values()].sort((a, b) => a.chainId - b.chainId);
}

export function render(root = reactiveRoot()) {
  const historical = collect(root).map((record) => ({ ...record, role: 'historical' }));
  return `// GENERATED by frontend/scripts/sync-keepers.mjs. Do not edit.
export interface KeeperRecord {
  chainId: number;
  hook: string;
  adapter: string;
  rc: string;
  epoch: number | null;
  paused: boolean;
  laneExplorer: string | null;
  lasnaExplorer: string | null;
  source: string;
  role: 'historical';
}

export interface JudgeKeeperRecord {
  chainId: number;
  hook: string;
  adapter: string;
  rc: string;
  epoch: number | null;
  paused: boolean;
  source: string;
}

export interface V1CallbackProof {
  chainId: number;
  hook: string;
  epoch: number;
  closeTx: string;
  finalizeTx: string;
  /** False when the source file has destination txs but no Lasna getCallbacks posting. */
  attested: boolean;
  source: string;
}

export const keeperRecords: readonly KeeperRecord[] = ${JSON.stringify(historical, null, 2)};

export const judgeKeepers: readonly JudgeKeeperRecord[] = ${JSON.stringify(collectJudge(root), null, 2)};

export const v1CallbackProofs: readonly V1CallbackProof[] = ${JSON.stringify(collectV1Proof(root), null, 2)};
`;
}

function main() {
  if (process.argv.includes('--retain-ethereum-proof')) retainEthereumProof(reactiveRoot());
  const text = render();
  const current = existsSync(OUTPUT) ? readFileSync(OUTPUT, 'utf8') : '';
  if (process.argv.includes('--check')) {
    if (current !== text) {
      console.error('src/live/keepers.generated.ts is out of date');
      process.exit(1);
    }
    console.log('src/live/keepers.generated.ts matches the reactive records');
    return;
  }
  writeFileSync(OUTPUT, text);
  console.log(`synced ${relative(FRONTEND_ROOT, OUTPUT)}`);
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main();
