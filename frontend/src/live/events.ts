import { decodeFunctionData, parseEventLogs, type Address, type Hex, type Log, type PublicClient } from 'viem';
import { ensembleHookAbi, ensembleRouterAbi, poolManagerAbi } from '../abis/generated';
import type { LiveLane } from './lanes';
import { decodeUint128, positionInfoSlot, positionKey } from './protocol';

/** The fields `decodeFeed` reads. A v1 `LiveLane` satisfies this, and so does an open-roster hook. */
export interface FeedTarget {
  hook: Address;
  router: Address;
  poolId: Hex;
}

export type FeedKind = 'ALLOCATION_APPLIED' | 'SwapObserved' | 'ObservationFlushed' | 'CuratorScored' | 'EpochScored' | 'FiveRangeAllocationEvidence';
export interface FeedEvent {
  kind: FeedKind;
  epoch: number;
  blockNumber: bigint;
  logIndex: number;
  transactionHash: Hex;
  args: Record<string, unknown>;
}

const FEED_KINDS = new Set<string>(['ALLOCATION_APPLIED', 'SwapObserved', 'ObservationFlushed', 'CuratorScored', 'EpochScored', 'FiveRangeAllocationEvidence']);

/** Latest block whose timestamp is <= `timestamp`. Brackets the answer from the chain's block time, then bisects. */
export async function blockAtOrBefore(client: PublicClient, timestamp: number, latest?: bigint): Promise<bigint> {
  let high = latest ?? (await client.getBlockNumber());
  const head = await client.getBlock({ blockNumber: high });
  if (Number(head.timestamp) <= timestamp) return high;
  const sampleSpan = high > 5_000n ? 5_000n : high;
  const sample = await client.getBlock({ blockNumber: high - sampleSpan });
  const blockTimeSeconds = Math.max(0.05, (Number(head.timestamp) - Number(sample.timestamp)) / Number(sampleSpan || 1n));
  const estimate = BigInt(Math.ceil((Number(head.timestamp) - timestamp) / blockTimeSeconds));
  const margin = estimate / 5n + 200n;
  let low = high > estimate + margin ? high - estimate - margin : 0n;
  const floor = await client.getBlock({ blockNumber: low });
  if (Number(floor.timestamp) > timestamp) low = 0n;
  else if (high > estimate - margin && estimate > margin) {
    const ceiling = high - estimate + margin;
    const top = await client.getBlock({ blockNumber: ceiling });
    if (Number(top.timestamp) > timestamp) high = ceiling;
  }
  while (low < high) {
    const mid = (low + high + 1n) / 2n;
    const block = await client.getBlock({ blockNumber: mid });
    if (Number(block.timestamp) <= timestamp) low = mid;
    else high = mid - 1n;
  }
  return low;
}

/** getLogs over [from, to] in chunks, halving the chunk when a public RPC rejects the range. */
export async function getLogsChunked(client: PublicClient, address: Address[], fromBlock: bigint, toBlock: bigint, initialChunk = 4_000n): Promise<Log[]> {
  const logs: Log[] = [];
  let chunk = initialChunk;
  let start = fromBlock;
  while (start <= toBlock) {
    const end = start + chunk - 1n > toBlock ? toBlock : start + chunk - 1n;
    try {
      logs.push(...(await client.getLogs({ address, fromBlock: start, toBlock: end })));
      start = end + 1n;
    } catch (error) {
      if (chunk <= 250n) throw error;
      chunk /= 2n;
    }
  }
  return logs;
}

export function decodeFeed(logs: Log[], lane: FeedTarget): FeedEvent[] {
  const hookLogs = logs.filter((log) => log.address.toLowerCase() === lane.hook.toLowerCase());
  const routerLogs = logs.filter((log) => log.address.toLowerCase() === lane.router.toLowerCase());
  const parsed = [
    ...parseEventLogs({ abi: ensembleHookAbi, logs: hookLogs, strict: false }),
    ...parseEventLogs({ abi: ensembleRouterAbi, logs: routerLogs, strict: false }),
  ];
  return parsed
    .filter((log) => FEED_KINDS.has(log.eventName as string))
    .filter((log) => {
      const poolId = (log.args as { poolId?: Hex }).poolId;
      return !poolId || poolId.toLowerCase() === lane.poolId.toLowerCase();
    })
    .map((log) => ({
      kind: log.eventName as FeedKind,
      epoch: Number((log.args as { epoch?: bigint }).epoch ?? 0n),
      blockNumber: log.blockNumber ?? 0n,
      logIndex: log.logIndex ?? 0,
      transactionHash: log.transactionHash as Hex,
      args: log.args as Record<string, unknown>,
    }))
    .sort((a, b) => (a.blockNumber === b.blockNumber ? a.logIndex - b.logIndex : a.blockNumber < b.blockNumber ? -1 : 1));
}

export interface LivePosition {
  index: number;
  salt: Hex;
  lower: number;
  upper: number;
  plannedLiquidity: bigint;
  amount0: bigint;
  amount1: bigint;
  liveLiquidity: bigint | null;
}

/** The exact five positions applied for an epoch, decoded from the applyFiveRangeAllocation calldata. */
export async function positionsFromApplyTx(client: PublicClient, lane: LiveLane, txHash: Hex): Promise<LivePosition[]> {
  const tx = await client.getTransaction({ hash: txHash });
  const decoded = decodeFunctionData({ abi: ensembleRouterAbi, data: tx.input });
  if (decoded.functionName !== 'applyFiveRangeAllocation') throw new Error('Transaction is not applyFiveRangeAllocation');
  const plan = (decoded.args as readonly [unknown, { legs: readonly { position: { salt: Hex; lower: number; upper: number; liquidity: bigint }; amount0: bigint; amount1: bigint }[] }])[1];
  const rows = plan.legs.map((leg, index) => ({ index, salt: leg.position.salt, lower: leg.position.lower, upper: leg.position.upper, plannedLiquidity: leg.position.liquidity, amount0: leg.amount0, amount1: leg.amount1, liveLiquidity: null as bigint | null }));
  const reads = await client.multicall({
    allowFailure: true,
    contracts: rows.map((row) => ({ address: lane.poolManager, abi: poolManagerAbi, functionName: 'extsload', args: [positionInfoSlot(lane.poolId, positionKey(lane.router, row.lower, row.upper, row.salt))] })) as never,
  });
  return rows.map((row, index) => {
    const read = reads[index] as { status: string; result?: Hex };
    return { ...row, liveLiquidity: read?.status === 'success' && read.result ? decodeUint128(read.result) : null };
  });
}
