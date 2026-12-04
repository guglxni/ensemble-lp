#!/usr/bin/env node
// Normalises the retained testnet evidence under ../deployments into frontend/src/data/deployments.json.
// Every address, hash, block, gas figure and timestamp in the output is copied from the evidence files; nothing is typed by hand.
//
//   node scripts/sync-deployments.mjs           write src/data/deployments.json
//   node scripts/sync-deployments.mjs --check   exit 1 if the committed file differs from the evidence
//
// ENSEMBLELP_DEPLOYMENTS_DIR overrides the evidence root (used only to preview unmerged evidence locally).
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
export const FRONTEND_ROOT = resolve(HERE, '..');
export const REPO_ROOT = resolve(FRONTEND_ROOT, '..');
export const OUTPUT = join(FRONTEND_ROOT, 'src', 'data', 'deployments.json');

export const LANES = [
  { lane: 'ethereum-sepolia', name: 'Ethereum Sepolia', short: 'Ethereum' },
  { lane: 'base-sepolia', name: 'Base Sepolia', short: 'Base' },
  { lane: 'unichain-sepolia', name: 'Unichain Sepolia', short: 'Unichain' },
  { lane: 'arbitrum-sepolia', name: 'Arbitrum Sepolia', short: 'Arbitrum' },
];

// Same labels as tools/testnet_live/report.py, so the site and docs/TESTNET.md read identically.
export const STAGE_LABELS = {
  core: 'Tokens, Router, Scoring',
  hook: 'Hook (CREATE2), Router wiring, swap helper',
  'pool-init': 'Initialise canonical v4 pool',
  'open-epoch': 'Open epoch 1',
  'commit-alice': 'Curator A commits',
  'commit-bob': 'Curator B commits',
  'mint-inventory': 'Mint demo inventory',
  'begin-reveal': 'Start reveal phase',
  'reveal-alice': 'Curator A reveals',
  'reveal-bob': 'Curator B reveals',
  lock: 'Lock valid cohort',
  apply: 'Apply five-range allocation',
  'swap-one': 'Swap 1 (observed)',
  'swap-two': 'Swap 2, opposite direction (observed)',
  close: 'Flush occupancy at exclusive end',
  finalize: 'Score epoch, update weights',
  remove: 'Remove five positions',
};

// Lifecycle phases shown on the site, in protocol order. Each retained stage belongs to exactly one phase.
export const PHASES = [
  { id: 'deploy', label: 'Deploy', stages: ['library-*', 'core', 'hook'] },
  { id: 'pool', label: 'Initialise pool', stages: ['pool-init'] },
  { id: 'open', label: 'Open epoch', stages: ['open-epoch', 'reset-epoch'] },
  { id: 'commit', label: 'Commit', stages: ['commit-alice', 'commit-bob'] },
  { id: 'inventory', label: 'Mint inventory', stages: ['mint-inventory'] },
  { id: 'reveal', label: 'Reveal', stages: ['begin-reveal', 'reveal-alice', 'reveal-bob'] },
  { id: 'aggregate', label: 'Aggregate', stages: ['lock'] },
  { id: 'allocate', label: 'Allocate five ranges', stages: ['apply'] },
  { id: 'observe', label: 'Observe tick time', stages: ['swap-one', 'swap-two', 'close'] },
  { id: 'score', label: 'Score and update weights', stages: ['finalize'] },
  { id: 'unwind', label: 'Unwind positions', stages: ['remove'] },
];

const PHASE_NAMES = ['IDLE', 'COMMIT', 'REVEAL', 'ACTIVE', 'CLOSING', 'FINALIZED'];
const AFTER_SWAP_FLAG = 0x40;
const HOOK_FLAG_MASK = 0x3fff;
const WAD = 10n ** 18n;

export function phaseOf(stage) {
  const found = PHASES.find(({ stages }) => stages.some((pattern) => (pattern.endsWith('*') ? stage.startsWith(pattern.slice(0, -1)) : pattern === stage)));
  return found ? found.id : 'other';
}

export function stageLabel(stage) {
  return STAGE_LABELS[stage] ?? stage.replace(/^library-/, 'Library ');
}

export function wadToDecimal(value) {
  const amount = BigInt(value);
  const whole = amount / WAD;
  const fraction = (amount % WAD).toString().padStart(18, '0').replace(/0+$/, '');
  return fraction ? `${whole}.${fraction}` : `${whole}`;
}

// Enum names are read from the protocol source so a raw value is never interpreted by hand.
export function solidityEnum(name, file = join(REPO_ROOT, 'protocol', 'src', 'types', 'EnsembleTypes.sol')) {
  const source = readFileSync(file, 'utf8');
  const body = new RegExp(`enum ${name} \\{([^}]*)\\}`).exec(source)?.[1];
  if (!body) throw new Error(`enum ${name} not found in ${file}`);
  return body.split(',').map((entry) => entry.trim()).filter(Boolean);
}

// finalEpochState mixes JSON numbers with `cast` output strings such as "-120", "2" or "1796240232 [1.796e9]".
export function castInt(value, field) {
  if (typeof value === 'number' && Number.isSafeInteger(value)) return value;
  const match = typeof value === 'string' ? /^(-?\d+)(?: \[[^\]]*\])?$/.exec(value.trim()) : null;
  if (!match) throw new Error(`${field}: expected an integer, got ${JSON.stringify(value)}`);
  const parsed = Number(match[1]);
  if (!Number.isSafeInteger(parsed)) throw new Error(`${field}: integer out of range`);
  return parsed;
}

export function castIntArray(value, field) {
  if (Array.isArray(value)) return value.map((entry, index) => castInt(entry, `${field}[${index}]`));
  const match = typeof value === 'string' ? /^\[(.*)\]$/.exec(value.trim()) : null;
  if (!match) throw new Error(`${field}: expected an integer array, got ${JSON.stringify(value)}`);
  return match[1].split(',').map((entry, index) => castInt(entry.trim(), `${field}[${index}]`));
}

function sha256(text) {
  return createHash('sha256').update(text).digest('hex');
}

function readJson(path, sources, root) {
  const text = readFileSync(path, 'utf8');
  sources.push({ path: relative(resolve(root, '..'), path).split('\\').join('/'), sha256: sha256(text) });
  return JSON.parse(text);
}

function hookFlags(address) {
  const low = Number(BigInt(address) & BigInt(HOOK_FLAG_MASK));
  return { low14Bits: `0x${low.toString(16).padStart(4, '0')}`, afterSwapOnly: low === AFTER_SWAP_FLAG };
}

function parseRevealArguments(raw) {
  const match = /^\[(\d+(?:,\s*\d+){4})\]$/.exec(String(raw).trim());
  if (!match) throw new Error(`unexpected reveal arguments: ${raw}`);
  return match[1].split(',').map((value) => value.trim());
}

function reveals(base, summary, sources, root) {
  const hashes = new Set(summary.transactions.map((tx) => tx.hash));
  return [
    { curator: 'alice', role: 'curatorA' },
    { curator: 'bob', role: 'curatorB' },
  ].map(({ curator, role }) => {
    const path = join(base, 'broadcast', `reveal-${curator}.json`);
    const log = readJson(path, sources, root);
    const tx = log.transactions.find((entry) => String(entry.function).startsWith('reveal('));
    if (!tx) throw new Error(`no reveal call in ${path}`);
    if (!hashes.has(tx.hash)) throw new Error(`reveal ${tx.hash} is not in the summary transaction list`);
    const qWad = parseRevealArguments(tx.arguments[0]);
    return { curator, address: summary.roles[role], tx: tx.hash, qWad, q: qWad.map(wadToDecimal) };
  });
}

function contracts(summary) {
  const { contracts: c } = summary;
  const rows = [
    { name: 'EnsembleHook', role: 'Hook · AFTER_SWAP only, CREATE2-mined', kind: 'core', address: c.EnsembleHook },
    { name: 'EnsembleRouter', role: 'Router · owns direct v4 positions', kind: 'core', address: c.EnsembleRouter },
    { name: 'EnsembleScoring', role: 'Scoring · log score and bounded weights', kind: 'core', address: c.EnsembleScoring },
    { name: 'SwapHelper', role: 'Swap helper · minimal unlock-callback router', kind: 'helper', address: c.SwapHelper },
    { name: 'PoolManager', role: 'Canonical Uniswap v4 PoolManager', kind: 'v4', address: summary.poolManager },
    { name: 'token0', role: 'Demo token0 · disposable mintable mock', kind: 'mock-token', address: c.tokens.token0 },
    { name: 'token1', role: 'Demo token1 · disposable mintable mock', kind: 'mock-token', address: c.tokens.token1 },
  ];
  for (const [name, address] of Object.entries(c.libraries).sort(([a], [b]) => a.localeCompare(b))) {
    rows.push({ name, role: 'Linked library', kind: 'library', address });
  }
  return rows;
}

const ADDRESS = /^0x[0-9a-fA-F]{40}$/;
const BYTES32 = /^0x[0-9a-fA-F]{64}$/;
const PUBLIC_DEMO_SCHEMA = 'ensemblelp-public-demo/v1';

/** deployments/<lane>/public-demo.json (written by the live-epoch operator); null when absent, an error when malformed. */
export function readPublicDemo(root, lane, chainId, sources) {
  const path = join(root, lane, 'public-demo.json');
  if (!existsSync(path)) return null;
  const demo = readJson(path, sources, root);
  const fail = (why) => { throw new Error(`${lane}/public-demo.json: ${why}`); };
  if (demo.schema !== PUBLIC_DEMO_SCHEMA) fail(`schema must be ${PUBLIC_DEMO_SCHEMA}`);
  if (demo.chainId !== chainId) fail(`chainId ${demo.chainId} does not match the lane (${chainId})`);
  for (const key of ['publicSwapRouter', 'hook', 'router', 'token0', 'token1']) if (!ADDRESS.test(String(demo[key]))) fail(`${key} must be an address`);
  if (!BYTES32.test(String(demo.poolId))) fail('poolId must be bytes32');
  for (const key of ['epoch', 'openedAt', 'observationEndsAt', 'fixedCloseCap']) if (!Number.isSafeInteger(demo[key]) || demo[key] < 0) fail(`${key} must be a non-negative integer`);
  const faucet = demo.faucet ?? {};
  if (faucet.mint !== undefined && typeof faucet.mint !== 'string') fail('faucet.mint must be a signature string');
  if (faucet.maxPerCallWei !== undefined && !/^\d+$/.test(String(faucet.maxPerCallWei))) fail('faucet.maxPerCallWei must be a decimal integer string');
  return {
    publicSwapRouter: demo.publicSwapRouter,
    hook: demo.hook,
    router: demo.router,
    poolId: demo.poolId,
    token0: demo.token0,
    token1: demo.token1,
    epoch: demo.epoch,
    openedAt: demo.openedAt,
    observationEndsAt: demo.observationEndsAt,
    fixedCloseCap: demo.fixedCloseCap,
    faucet: { mint: faucet.mint ?? 'mint(address,uint256)', maxPerCallWei: faucet.maxPerCallWei ?? null },
    notes: typeof demo.notes === 'string' ? demo.notes : null,
  };
}

export function normaliseLane(root, { lane, name, short }) {
  const base = join(root, lane, 'live');
  const sources = [];
  const summary = readJson(join(base, 'summary.json'), sources, root);
  const verify = readJson(join(base, 'verify.json'), sources, root);
  const detail = new Map(verify.transactions.map((tx) => [tx.hash, tx]));
  const transactions = summary.transactions.map((tx, index) => {
    const row = detail.get(tx.hash);
    if (!row) throw new Error(`${lane}: ${tx.hash} missing from verify.json`);
    return {
      index: index + 1,
      stage: tx.stage,
      label: stageLabel(tx.stage),
      phase: phaseOf(tx.stage),
      hash: tx.hash,
      block: row.block,
      gasUsed: row.gasUsed,
      status: row.status,
      finalized: row.finalized === true,
    };
  });
  const state = summary.finalEpochState;
  const blocks = transactions.map((tx) => tx.block);
  const observationStartedAt = castInt(state.observationStartedAt, 'observationStartedAt');
  const observationEndsAt = castInt(state.observationEndsAt, 'observationEndsAt');
  const elapsedSeconds = castIntArray(state.elapsedSeconds, 'elapsedSeconds');
  const finalizeReason = castInt(state.finalizeReason, 'finalizeReason');
  if (elapsedSeconds.reduce((sum, seconds) => sum + seconds, 0) !== observationEndsAt - observationStartedAt) {
    throw new Error(`${lane}: elapsedSeconds do not sum to the observation window`);
  }
  return {
    lane,
    name,
    short,
    chainId: summary.chainId,
    explorer: summary.explorer,
    mode: summary.mode,
    schema: summary.schema,
    poolId: summary.poolId,
    poolManager: summary.poolManager,
    hook: {
      address: summary.contracts.EnsembleHook,
      ...hookFlags(summary.contracts.EnsembleHook),
      salt: summary.hookMining.salt,
      attempts: summary.hookMining.attempts,
      factory: summary.hookMining.factory,
    },
    contracts: contracts(summary),
    roles: Object.entries(summary.roles).map(([role, address]) => ({ role, address })),
    epoch: {
      epoch: castInt(state.epoch, 'epoch'),
      phase: PHASE_NAMES[castInt(state.phase, 'phase')] ?? `UNKNOWN_${state.phase}`,
      openedAt: castInt(state.openedAt, 'openedAt'),
      commitDeadline: castInt(state.commitDeadline, 'commitDeadline'),
      revealDeadline: castInt(state.revealDeadline, 'revealDeadline'),
      observationStartedAt,
      observationEndsAt,
      observationSeconds: observationEndsAt - observationStartedAt,
      elapsedSeconds,
      swapCount: castInt(state.observationSwapCount, 'observationSwapCount'),
      startingTick: castInt(state.startingTick, 'startingTick'),
      lastTick: castInt(state.lastTick, 'lastTick'),
      finalizeReason,
      finalizeReasonName: solidityEnum('FinalizeReason')[finalizeReason] ?? null,
      configHash: state.configHash,
      gridHash: state.gridHash,
      rosterHash: state.rosterHash,
      policyDigest: state.policyDigest,
    },
    allocation: { activeSetHash: summary.allocation.activeSetHash, evidenceHash: summary.allocation.evidenceHash },
    reveals: reveals(base, summary, sources, root),
    verify: {
      phase: verify.phase,
      allFinalized: verify.allFinalized === true,
      finalizedHead: verify.finalizedHead,
      finalizedCount: verify.transactions.filter((tx) => tx.finalized === true).length,
      successCount: verify.transactions.filter((tx) => tx.status === 'SUCCESS').length,
      total: verify.transactions.length,
    },
    totals: {
      transactions: transactions.length,
      gasUsed: transactions.reduce((sum, tx) => sum + tx.gasUsed, 0),
      firstBlock: Math.min(...blocks),
      lastBlock: Math.max(...blocks),
    },
    transactions,
    publicDemo: readPublicDemo(root, lane, summary.chainId, sources),
    sources,
  };
}

const REACTIVE_SCHEMA = 'ensemblelp-reactive-keeper/v1';

function reactiveLabel(stage, epoch) {
  if (stage.startsWith('fallback-')) return `Manual fallback: ${stage.slice('fallback-'.length)}`;
  const own = {
    'fund-lasna': 'Fund Lasna deployer (official faucet)',
    'reset-epoch': 'Reset finished epoch',
    'open-epoch': `Open epoch ${epoch} (new epoch)`,
    'deploy-rc': 'Deploy Reactive contract (Lasna)',
    'deploy-adapter': 'Deploy destination adapter',
    'set-callback': 'Bind RC callback to adapter',
    'fund-rc-reserves': 'Fund RC reserves (Lasna)',
    'fund-adapter-reserves': 'Fund adapter reserves at callback proxy',
    'pause-rc': 'Pause RC subscription',
  };
  return own[stage] ?? stageLabel(stage);
}

export function normaliseReactive(root) {
  const base = join(root, 'reactive');
  const summaryPath = join(base, 'summary.json');
  if (!existsSync(summaryPath)) return null;
  const sources = [];
  const summary = readJson(summaryPath, sources, root);
  if (summary.schema !== REACTIVE_SCHEMA) return { recognised: false, schema: String(summary.schema ?? 'missing'), sources };
  const verifyPath = join(base, 'verify.json');
  const verify = existsSync(verifyPath) ? readJson(verifyPath, sources, root) : null;
  const diagnosisPath = join(base, 'diagnosis', 'cron100-record-vs-react-filter.json');
  const diagnosis = existsSync(diagnosisPath) ? readJson(diagnosisPath, sources, root) : null;
  const keeper = summary.keeper ?? {};
  const requests = Array.isArray(keeper.rcRequests) ? keeper.rcRequests : [];
  const events = Array.isArray(keeper.destinationEvents) ? keeper.destinationEvents : [];
  const applied = events.filter((event) => event.event === 'EpochKeepApplied');
  const detail = new Map((verify?.transactions ?? []).map((tx) => [tx.hash, tx]));
  const epochNumber = summary.epoch?.epoch;
  const transactions = (summary.transactions ?? []).map((tx, index) => {
    const row = detail.get(tx.hash) ?? {};
    return {
      index: index + 1,
      stage: tx.stage,
      label: reactiveLabel(tx.stage, epochNumber),
      chain: tx.chain === 'lasna' ? 'lasna' : 'lane',
      manualFallback: tx.stage.startsWith('fallback-'),
      hash: tx.hash,
      block: row.block ?? null,
      gasUsed: row.gasUsed ?? tx.gasUsed ?? null,
      status: row.status ?? null,
      finalized: row.finalized === true,
    };
  });
  const findingDoc = 'verification/HOOK-10-REACTIVE-TESTNET-FINDING-01.md';
  const finding = diagnosis?.observedTicks?.length
    ? {
        summary: diagnosis.finding,
        expected: { opCode: diagnosis.expectedByFrozenRc.opCode, topic1: diagnosis.expectedByFrozenRc.topic1, dataLength: diagnosis.expectedByFrozenRc.dataLength },
        ticks: diagnosis.observedTicks.map((tick) => ({
          cronTransaction: tick.cronTransaction,
          cronBlock: tick.cronBlock,
          reactiveTransaction: tick.reactiveTransaction,
          reactiveGasUsed: tick.reactiveGasUsed,
          opCode: tick.logRecordAsDeliveredToReact.opCode,
          topic1: String(tick.logRecordAsDeliveredToReact.topic1),
          dataLength: tick.logRecordAsDeliveredToReact.dataLength,
          outcome: tick.outcomeInRc,
        })),
        document: existsSync(join(resolve(root, '..'), findingDoc)) ? findingDoc : null,
      }
    : null;
  return {
    recognised: true,
    schema: summary.schema,
    lane: summary.lane,
    laneChainId: summary.laneChainId,
    lasnaChainId: summary.lasnaChainId,
    explorers: summary.explorers,
    issue: summary.issue ?? null,
    hook: summary.hook,
    poolId: summary.poolId,
    epoch: {
      epoch: epochNumber,
      configHash: summary.epoch?.configHash ?? null,
      observationStartedAt: summary.active?.observationStartedAt ?? null,
      observationEndsAt: summary.active?.observationEndsAt ?? null,
      finalPhase: keeper.finalReadback?.state?.phase === undefined ? null : PHASE_NAMES[castInt(keeper.finalReadback.state.phase, 'reactive phase')] ?? null,
    },
    rc: keeper.rc ? { address: keeper.rc.address, transaction: keeper.rc.transaction, block: keeper.rc.block } : null,
    adapter: keeper.adapter ? { address: keeper.adapter.address, transaction: keeper.adapter.transaction, block: keeper.adapter.block } : null,
    network: summary.reactiveNetwork
      ? { callbackProxy: summary.reactiveNetwork.callbackProxy, system: summary.reactiveNetwork.system, cronEmitter: summary.reactiveNetwork.cronEmitter, cron100Topic0: summary.reactiveNetwork.cron100Topic0 }
      : null,
    parameters: summary.parameters
      ? { callbackSignature: summary.parameters.callbackSignature, callbackSelector: summary.parameters.callbackSelector, callbackGasLimit: summary.parameters.callbackGasLimit, maxRequests: summary.parameters.maxRequests }
      : null,
    armed: {
      rcSubscribed: keeper.readback?.rc?.subscribed ?? null,
      rcCallback: keeper.readback?.rc?.callback ?? null,
      adapterCallbackSender: keeper.readback?.adapter?._CALLBACK_SENDER ?? null,
      adapterServiceProvider: keeper.readback?.adapter?._SERVICE_PROVIDER ?? null,
    },
    final: {
      subscribed: keeper.finalReadback?.rcStatus?.subscribed ?? null,
      remainingRequests: keeper.finalReadback?.rcStatus?.remainingRequests ?? null,
      paused: keeper.pause ? { transaction: keeper.pause.transaction, block: keeper.pause.block } : null,
    },
    callbacks: {
      requested: requests.length,
      destinationEvents: events.map((event) => ({
        event: event.event,
        kind: event.action ?? event.outcome ?? null,
        requestKey: event.requestKey ?? null,
        transaction: event.transactionHash ?? null,
        block: event.blockNumber ?? null,
        gasUsed: event.gasUsed ?? null,
      })),
      applied: applied.length,
      proven: requests.length > 0 && applied.length > 0,
    },
    manualFallback: transactions.filter((tx) => tx.manualFallback).map((tx) => tx.stage),
    monitor: summary.monitor
      ? { note: summary.monitor.note ?? null, runs: (summary.monitor.runs ?? []).map((run) => ({ kind: run.kind, verdict: run.verdict })) }
      : null,
    verify: verify
      ? {
          phase: verify.phase ?? null,
          allFinalized: verify.allFinalized === true,
          finalizedCount: verify.transactions.filter((tx) => tx.finalized === true).length,
          total: verify.transactions.length,
        }
      : null,
    finding,
    transactions,
    sources,
  };
}

export function buildDeployments(root = process.env.ENSEMBLELP_DEPLOYMENTS_DIR ? resolve(process.env.ENSEMBLELP_DEPLOYMENTS_DIR) : join(REPO_ROOT, 'deployments')) {
  const lanes = LANES.filter(({ lane }) => existsSync(join(root, lane, 'live', 'summary.json'))).map((entry) => normaliseLane(root, entry));
  return {
    schema: 'ensemblelp-frontend-deployments/v1',
    generatedBy: 'frontend/scripts/sync-deployments.mjs',
    phases: PHASES.map(({ id, label }) => ({ id, label })),
    lanes,
    reactive: normaliseReactive(root),
  };
}

export function serialise(data) {
  return `${JSON.stringify(data, null, 2)}\n`;
}

function main() {
  const text = serialise(buildDeployments());
  const check = process.argv.includes('--check');
  const current = existsSync(OUTPUT) ? readFileSync(OUTPUT, 'utf8') : '';
  if (check) {
    if (current !== text) {
      console.error('src/data/deployments.json is out of date with ../deployments; run: npm run sync:data');
      process.exit(1);
    }
    console.log('src/data/deployments.json matches the retained evidence');
    return;
  }
  if (current !== text) writeFileSync(OUTPUT, text);
  console.log(`synced ${relative(FRONTEND_ROOT, OUTPUT)}`);
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main();
