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

function reactiveRoot() {
  return resolve(process.env.ENSEMBLELP_REACTIVE_ROOT ?? join(FRONTEND_ROOT, '..', '..', 'ensemble-lp', 'deployments', 'reactive'));
}

function walkSummaries(dir, out = []) {
  if (!existsSync(dir)) return out;
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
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

function walk(value, visit) {
  if (!value || typeof value !== 'object') return;
  if (Array.isArray(value)) {
    for (const item of value) walk(item, visit);
    return;
  }
  visit(value);
  for (const child of Object.values(value)) walk(child, visit);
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

/** Destination callback txs on the v1 Unichain hook. No getCallbacks field means the Lasna post is absent. */
export function collectV1Proof(root) {
  const path = join(root, 'proof-uni', 'state.json');
  if (!existsSync(path)) return [];
  const json = JSON.parse(readFileSync(path, 'utf8'));
  const events = [];
  walk(json, (obj) => {
    if ((obj.action === 'REQUEST_CLOSE' || obj.action === 'FINALIZE_MANUAL') && typeof obj.transactionHash === 'string' && TX.test(obj.transactionHash)) {
      events.push(obj);
    }
  });
  const hook = typeof json.env?.LIVE_HOOK === 'string' && ADDRESS.test(json.env.LIVE_HOOK) ? json.env.LIVE_HOOK : null;
  if (!hook) return [];
  const match = (action) => events.find((event) => event.action === action && Number(event.epoch) === 2 && String(event.hook).toLowerCase() === hook.toLowerCase());
  const close = match('REQUEST_CLOSE');
  const finalize = match('FINALIZE_MANUAL');
  if (!close || !finalize) return [];
  return [{
    chainId: LANE_CHAIN['unichain-sepolia'],
    hook,
    epoch: 2,
    closeTx: close.transactionHash,
    finalizeTx: finalize.transactionHash,
    attested: JSON.stringify(json).includes('getCallbacks'),
    source: relative(root, path),
  }];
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
