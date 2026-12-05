import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { decodeEventLog, parseAbi, toEventSelector } from 'viem';

const root = fileURLToPath(new URL('../../', import.meta.url));
const output = resolve(root, 'frontend/src/data/epoch-replay.json');
const read = (path) => JSON.parse(readFileSync(path, 'utf8'));
const observationAbi = parseAbi([
  'event ObservationFlushed(bytes32 indexed poolId, uint64 indexed epoch, uint64 from, uint64 to, int24 priorTick, uint8 bin, uint64 elapsed, uint64 binTotalElapsed)',
  'event SwapObserved(bytes32 indexed poolId, uint64 indexed epoch, int24 previousTick, int24 currentTick, address sender)',
]);
const swapAbi = parseAbi([
  'event Swap(bytes32 indexed id, address indexed sender, int128 amount0, int128 amount1, uint160 sqrtPriceX96, uint128 liquidity, int24 tick, uint24 fee)',
]);
const hookTopics = new Set(observationAbi.map((event) => toEventSelector(event)));
const swapTopic = toEventSelector(swapAbi[0]);
const same = (a, b) => typeof a === 'string' && typeof b === 'string' && a.toLowerCase() === b.toLowerCase();

function quantity(value) {
  if (typeof value !== 'string' || !/^0x[\da-f]+$/i.test(value)) throw new Error('Invalid receipt quantity');
  return BigInt(value);
}

function index(value) {
  const number = Number(quantity(value));
  if (!Number.isSafeInteger(number)) throw new Error('Receipt index exceeds safe integer range');
  return number;
}

function requireEvidence(condition, message) {
  if (!condition) throw new Error(message);
}

export function buildEpochReplay(lane, verification, receipts) {
  const { epoch } = lane;
  requireEvidence(
    verification.chainId === lane.chainId && verification.allFinalized && verification.phase === 'FINALIZED' &&
    epoch.phase === 'FINALIZED' && verification.transactions.length === lane.transactions.length,
    'Retained verification does not cover the finalized epoch',
  );
  const verified = new Map(verification.transactions.map((r) => [r.hash.toLowerCase(), r]));
  requireEvidence(verified.size === verification.transactions.length, 'Duplicate verified receipt');
  const byHash = new Map(receipts.map((r) => [r.transactionHash.toLowerCase(), r]));
  requireEvidence(byHash.size === receipts.length, 'Duplicate archived receipt');
  const used = new Set();
  const retained = [];
  let expectedReceipts = 0;
  for (const tx of lane.transactions) {
    const hash = tx.hash.toLowerCase();
    const check = verified.get(hash);
    requireEvidence(!used.has(hash) && check?.finalized && check.status === 'SUCCESS' && tx.finalized &&
      tx.block === check.block && check.block <= verification.finalizedHead && check.stage === tx.stage,
    'Unverified epoch transaction');
    used.add(hash);
    if (tx.phase === 'deploy' || tx.phase === 'pool') continue;
    expectedReceipts++;
    const receipt = byHash.get(hash);
    const matches = receipt?.status === '0x1' && same(receipt.blockHash, check.blockHash) &&
      index(receipt.blockNumber) === check.block && quantity(receipt.gasUsed) === BigInt(check.gasUsed);
    if (!matches) {
      requireEvidence(tx.phase !== 'observe' && tx.phase !== 'allocate' && tx.phase !== 'score',
        'Missing or mismatched observation receipt');
      continue;
    }
    retained.push({ receipt, stage: tx.stage, block: check.block, txIndex: index(receipt.transactionIndex) });
  }
  retained.sort((a, b) => a.block - b.block || a.txIndex - b.txIndex);

  const elapsed = [0, 0, 0, 0, 0];
  const swaps = [];
  const intervals = [];
  let lastEnd = BigInt(epoch.observationStartedAt);
  let tick = epoch.startingTick;
  let executionWei = 0n;
  let l1DataWei = 0n;
  let l1DataReceipts = 0;
  const opStack = lane.chainId === 1301 || lane.chainId === 84532;

  for (const { receipt, block, stage, txIndex } of retained) {
    executionWei += quantity(receipt.gasUsed) * quantity(receipt.effectiveGasPrice);
    if (opStack && receipt.l1Fee != null) {
      l1DataWei += quantity(receipt.l1Fee);
      l1DataReceipts++;
    }
    const logIndexes = new Set();
    let pendingSwap = null;
    for (const log of [...receipt.logs].sort((a, b) => index(a.logIndex) - index(b.logIndex))) {
      const logIndex = index(log.logIndex);
      requireEvidence(!log.removed && !logIndexes.has(logIndex) && same(log.blockHash, receipt.blockHash) &&
        same(log.transactionHash, receipt.transactionHash) && index(log.transactionIndex) === txIndex &&
        index(log.blockNumber) === block, 'Invalid archived log identity');
      logIndexes.add(logIndex);
      const identity = { block, blockHash: receipt.blockHash, txHash: receipt.transactionHash, txIndex, logIndex, emitter: log.address };
      if (same(log.address, lane.poolManager) && log.topics[0] === swapTopic && same(log.topics[1], lane.poolId)) {
        requireEvidence(pendingSwap === null, 'Pool swap missing its hook observation');
        const { args } = decodeEventLog({ abi: swapAbi, data: log.data, topics: log.topics });
        pendingSwap = { ...identity, ...args };
      }
      if (!same(log.address, lane.hook.address) || !hookTopics.has(log.topics[0])) continue;
      const { eventName, args } = decodeEventLog({ abi: observationAbi, data: log.data, topics: log.topics });
      requireEvidence(same(args.poolId, lane.poolId) && args.epoch === BigInt(epoch.epoch), 'Observation identity mismatch');
      if (eventName === 'SwapObserved') {
        requireEvidence(pendingSwap && args.previousTick === tick && args.currentTick === pendingSwap.tick &&
          same(args.sender, pendingSwap.sender), 'Swap and hook evidence diverge');
        swaps.push({ ...identity, poolLogIndex: pendingSwap.logIndex, tick: args.currentTick,
          amount0: pendingSwap.amount0.toString(), amount1: pendingSwap.amount1.toString() });
        tick = args.currentTick;
        pendingSwap = null;
      } else {
        requireEvidence(args.priorTick === tick && args.from === lastEnd && args.to > args.from &&
          args.to <= BigInt(epoch.observationEndsAt) && args.to - args.from === args.elapsed && args.bin < 5,
        'Incomplete or inconsistent dwell interval');
        elapsed[args.bin] += Number(args.elapsed);
        requireEvidence(BigInt(elapsed[args.bin]) === args.binTotalElapsed, 'Dwell accumulator mismatch');
        intervals.push({ ...identity, stage, from: Number(args.from), to: Number(args.to), tick, bin: args.bin });
        lastEnd = args.to;
      }
    }
    requireEvidence(pendingSwap === null, 'Pool swap missing its hook observation');
  }
  requireEvidence(lastEnd === BigInt(epoch.observationEndsAt) && swaps.length === epoch.swapCount &&
    elapsed.every((seconds, bin) => seconds === epoch.elapsedSeconds[bin]), 'Replay does not reproduce the finalized occupancy');

  return {
    lane: lane.lane, chainId: lane.chainId, hook: lane.hook.address, poolId: lane.poolId,
    epoch: epoch.epoch, configHash: epoch.configHash, gridHash: epoch.gridHash,
    commitCutoff: epoch.commitDeadline, observationStart: epoch.observationStartedAt,
    observationEnd: epoch.observationEndsAt, finalityObservedAt: null,
    finalizedHead: verification.finalizedHead, elapsedSeconds: elapsed, intervals, swaps,
    costs: {
      receiptCount: retained.length, expectedReceipts, scope: 'open-through-unwind', executionWei: executionWei.toString(),
      l1DataWei: opStack && l1DataReceipts === retained.length ? l1DataWei.toString() : null,
      l1DataReceipts, quoteCurrency: null, realizedReturn: null,
    },
  };
}

export function buildReplayCorpus() {
  const { lanes } = read(resolve(root, 'frontend/src/data/deployments.json'));
  const deployments = process.env.ENSEMBLELP_DEPLOYMENTS_DIR ?? resolve(root, 'deployments');
  return { schema: 1, source: 'retained-finalized-receipts', epochs: lanes.map((lane) => {
    const dir = resolve(deployments, lane.lane, 'live');
    const receipts = readdirSync(resolve(dir, 'broadcast')).filter((file) => file.endsWith('.json')).flatMap((file) => {
      const run = read(resolve(dir, 'broadcast', file));
      requireEvidence(run.chain === lane.chainId, 'Wrong chain in archived broadcast');
      return run.receipts;
    });
    return buildEpochReplay(lane, read(resolve(dir, 'verify.json')), receipts);
  }) };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const rendered = JSON.stringify(buildReplayCorpus(), null, 2) + '\n';
  if (process.argv.includes('--check')) {
    requireEvidence(readFileSync(output, 'utf8') === rendered, 'Epoch replay report is out of date');
  } else {
    writeFileSync(output, rendered);
  }
}
