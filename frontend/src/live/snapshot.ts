import type { Address, Hex, PublicClient } from 'viem';
import { ensembleHookAbi, ensembleRouterAbi, mockErc20Abi, poolManagerAbi } from '../abis/generated';
import type { LiveLane } from './lanes';
import { AGGREGATE_REASONS, FINALIZE_REASONS, PHASES, decodeSlot0, decodeUint128, fiveBinCuts, poolLiquiditySlot, poolStateSlot, type PhaseName } from './protocol';

export interface CuratorView {
  address: Address;
  weight: bigint;
  commitment: Hex;
  committed: boolean;
  revealed: boolean;
  valid: boolean;
  scored: boolean;
  qWad: bigint[];
  score: { available: boolean; score: bigint; oldWeight: bigint; newWeight: bigint } | null;
}

export interface LaneSnapshot {
  chainId: number;
  block: { number: bigint; timestamp: number };
  fetchedAtMs: number;
  owner: Address;
  phase: PhaseName;
  epoch: number;
  generation: number;
  openingReferenceTick: number;
  openedAt: number;
  commitDeadline: number;
  revealDeadline: number;
  activationDeadline: number;
  fixedCloseCap: number;
  observationInitialized: boolean;
  observationStartedAt: number;
  observationEndsAt: number;
  startingTick: number;
  lastObservedAt: number;
  lastTick: number;
  swapCount: number;
  elapsedSeconds: number[];
  validCohortLocked: boolean;
  finalizeReason: (typeof FINALIZE_REASONS)[number];
  gridHash: Hex;
  rosterHash: Hex;
  configHash: Hex;
  policyDigest: Hex;
  activePositionSetHash: Hex;
  allocationHash: Hex;
  config: { commitDuration: number; revealDuration: number; observationDuration: number; callbackGracePeriod: number; tickSpacing: number; centralHalfWidth: number };
  cuts: [number, number, number, number] | null;
  policy: { aggregateQWad: bigint[]; reason: (typeof AGGREGATE_REASONS)[number]; allocationHash: Hex; predictorScoreSetHash: Hex };
  curators: [CuratorView, CuratorView];
  epochScore: { available: boolean; yWad: bigint[]; scoreSetHash: Hex } | null;
  router: { active: boolean; positionSetHash: Hex; evidenceHash: Hex; owner: Address };
  pool: { tick: number; sqrtPriceX96: bigint; lpFee: number; liquidity: bigint };
  inventory: { router0: bigint; router1: bigint; helper0: bigint; helper1: bigint };
  poolKey: { currency0: Address; currency1: Address; fee: number; tickSpacing: number; hooks: Address };
}

type Call = { address: Address; abi: readonly unknown[]; functionName: string; args?: readonly unknown[] };

function hook(lane: LiveLane, functionName: string, args?: readonly unknown[]): Call {
  return { address: lane.hook, abi: ensembleHookAbi, functionName, ...(args ? { args } : {}) };
}

/** Reads one coherent view of a lane. Throws only if the core state read fails; optional reads degrade to null. */
export async function fetchSnapshot(client: PublicClient, lane: LiveLane): Promise<LaneSnapshot> {
  const block = await client.getBlock({ blockTag: 'latest' });
  const blockNumber = block.number;
  const first = await client.multicall({
    blockNumber,
    allowFailure: true,
    contracts: [
      hook(lane, 'getState'),
      hook(lane, 'getConfig'),
      hook(lane, 'getRoster'),
      hook(lane, 'owner'),
      hook(lane, 'poolKey'),
      { address: lane.poolManager, abi: poolManagerAbi, functionName: 'extsload', args: [poolStateSlot(lane.poolId)] },
      { address: lane.poolManager, abi: poolManagerAbi, functionName: 'extsload', args: [poolLiquiditySlot(lane.poolId)] },
      { address: lane.token0, abi: mockErc20Abi, functionName: 'balanceOf', args: [lane.router] },
      { address: lane.token1, abi: mockErc20Abi, functionName: 'balanceOf', args: [lane.router] },
      { address: lane.token0, abi: mockErc20Abi, functionName: 'balanceOf', args: [lane.swapHelper] },
      { address: lane.token1, abi: mockErc20Abi, functionName: 'balanceOf', args: [lane.swapHelper] },
      { address: lane.router, abi: ensembleRouterAbi, functionName: 'owner' },
    ] as never,
  });
  const [stateR, configR, rosterR, ownerR, keyR, slot0R, liqR, r0, r1, h0, h1, routerOwnerR] = first as Array<{ status: 'success' | 'failure'; result?: unknown; error?: Error }>;
  if (stateR?.status !== 'success') throw stateR?.error ?? new Error('getState failed');
  const state = stateR.result as Record<string, unknown> & { elapsedSeconds: readonly bigint[] };
  const config = (configR?.result ?? {}) as Record<string, bigint | number>;
  const roster = (rosterR?.result ?? [[], [], '0x']) as readonly [readonly Address[], readonly bigint[], Hex];
  const epoch = BigInt(state.epoch as bigint);
  const curatorsAddr = roster[0];
  const second = await client.multicall({
    blockNumber,
    allowFailure: true,
    contracts: [
      hook(lane, 'getPolicy', [epoch]),
      hook(lane, 'getForecast', [epoch, curatorsAddr[0]]),
      hook(lane, 'getForecast', [epoch, curatorsAddr[1]]),
      hook(lane, 'getEpochScore', [epoch]),
      hook(lane, 'getCuratorScore', [epoch, curatorsAddr[0]]),
      hook(lane, 'getCuratorScore', [epoch, curatorsAddr[1]]),
      { address: lane.router, abi: ensembleRouterAbi, functionName: 'fiveRangeAllocationActive', args: [epoch] },
      { address: lane.router, abi: ensembleRouterAbi, functionName: 'fiveRangeCurrentPositionSetHash', args: [epoch] },
      { address: lane.router, abi: ensembleRouterAbi, functionName: 'fiveRangeAllocationEvidenceHash', args: [epoch] },
    ] as never,
  });
  const [policyR, fa, fb, esR, csa, csb, activeR, setR, evR] = second as Array<{ status: string; result?: unknown }>;
  const n = (value: unknown) => Number(value as bigint);
  const tickSpacing = n(config.tickSpacing ?? 0);
  const halfWidth = n(config.centralHalfWidth ?? 0);
  let cuts: LaneSnapshot['cuts'] = null;
  try {
    if (tickSpacing > 0 && halfWidth > 0) cuts = fiveBinCuts(n(state.openingReferenceTick), tickSpacing, halfWidth);
  } catch {
    cuts = null;
  }
  const policy = (policyR?.result ?? {}) as { aggregateQWad?: readonly bigint[]; reason?: number; allocationHash?: Hex; predictorScoreSetHash?: Hex };
  const curator = (index: 0 | 1, forecast: unknown, score: unknown): CuratorView => {
    const f = (forecast ?? {}) as { commitment?: Hex; qWad?: readonly bigint[]; revealed?: boolean; valid?: boolean; scored?: boolean };
    const s = score as { available: boolean; score: bigint; oldWeight: bigint; newWeight: bigint } | undefined;
    const commitment = (f.commitment ?? `0x${'0'.repeat(64)}`) as Hex;
    return {
      address: curatorsAddr[index] as Address,
      weight: roster[1][index] ?? 0n,
      commitment,
      committed: BigInt(commitment) !== 0n,
      revealed: Boolean(f.revealed),
      valid: Boolean(f.valid),
      scored: Boolean(f.scored),
      qWad: [...(f.qWad ?? [])],
      score: s && s.available ? { available: true, score: s.score, oldWeight: s.oldWeight, newWeight: s.newWeight } : null,
    };
  };
  const slot0 = slot0R?.status === 'success' ? decodeSlot0(slot0R.result as Hex) : { tick: 0, sqrtPriceX96: 0n, lpFee: 0, protocolFee: 0 };
  const key = (keyR?.result ?? {}) as { currency0: Address; currency1: Address; fee: number; tickSpacing: number; hooks: Address };
  const es = esR?.result as { available: boolean; yWad: readonly bigint[]; scoreSetHash: Hex } | undefined;
  return {
    chainId: lane.chainId,
    block: { number: blockNumber, timestamp: Number(block.timestamp) },
    fetchedAtMs: Date.now(),
    owner: (ownerR?.result ?? lane.retainedOwner) as Address,
    phase: PHASES[n(state.phase)] ?? 'IDLE',
    epoch: Number(epoch),
    generation: n(state.generation),
    openingReferenceTick: n(state.openingReferenceTick),
    openedAt: n(state.openedAt),
    commitDeadline: n(state.commitDeadline),
    revealDeadline: n(state.revealDeadline),
    activationDeadline: n(state.activationDeadline),
    fixedCloseCap: n(state.fixedCloseCap),
    observationInitialized: Boolean(state.observationInitialized),
    observationStartedAt: n(state.observationStartedAt),
    observationEndsAt: n(state.observationEndsAt),
    startingTick: n(state.startingTick),
    lastObservedAt: n(state.lastObservedAt),
    lastTick: n(state.lastTick),
    swapCount: n(state.observationSwapCount),
    elapsedSeconds: state.elapsedSeconds.map((value) => Number(value)),
    validCohortLocked: Boolean(state.validCohortLocked),
    finalizeReason: FINALIZE_REASONS[n(state.finalizeReason)] ?? 'NONE',
    gridHash: state.gridHash as Hex,
    rosterHash: state.rosterHash as Hex,
    configHash: state.configHash as Hex,
    policyDigest: state.policyDigest as Hex,
    activePositionSetHash: state.activePositionSetHash as Hex,
    allocationHash: state.allocationHash as Hex,
    config: {
      commitDuration: n(config.commitDuration ?? 0),
      revealDuration: n(config.revealDuration ?? 0),
      observationDuration: n(config.observationDuration ?? 0),
      callbackGracePeriod: n(config.callbackGracePeriod ?? 0),
      tickSpacing,
      centralHalfWidth: halfWidth,
    },
    cuts,
    policy: {
      aggregateQWad: [...(policy.aggregateQWad ?? [])],
      reason: AGGREGATE_REASONS[policy.reason ?? 0] ?? 'NONE',
      allocationHash: (policy.allocationHash ?? `0x${'0'.repeat(64)}`) as Hex,
      predictorScoreSetHash: (policy.predictorScoreSetHash ?? `0x${'0'.repeat(64)}`) as Hex,
    },
    curators: [curator(0, fa?.result, csa?.result), curator(1, fb?.result, csb?.result)],
    epochScore: es && es.available ? { available: true, yWad: [...es.yWad], scoreSetHash: es.scoreSetHash } : null,
    router: {
      active: activeR?.result === true,
      positionSetHash: (setR?.result ?? `0x${'0'.repeat(64)}`) as Hex,
      evidenceHash: (evR?.result ?? `0x${'0'.repeat(64)}`) as Hex,
      owner: (routerOwnerR?.result ?? lane.retainedOwner) as Address,
    },
    pool: { tick: slot0.tick, sqrtPriceX96: slot0.sqrtPriceX96, lpFee: slot0.lpFee, liquidity: liqR?.status === 'success' ? decodeUint128(liqR.result as Hex) : 0n },
    inventory: {
      router0: (r0?.result as bigint | undefined) ?? 0n,
      router1: (r1?.result as bigint | undefined) ?? 0n,
      helper0: (h0?.result as bigint | undefined) ?? 0n,
      helper1: (h1?.result as bigint | undefined) ?? 0n,
    },
    poolKey: key,
  };
}

/** Seconds of the current bin accrued since the last flush; the hook credits them on the next swap or close. */
export function pendingAccrual(snapshot: LaneSnapshot, chainNow: number): { bin: number; seconds: number } | null {
  if (snapshot.phase !== 'ACTIVE' || !snapshot.observationInitialized || !snapshot.cuts) return null;
  const until = Math.min(chainNow, snapshot.observationEndsAt);
  const seconds = Math.max(0, until - snapshot.lastObservedAt);
  const tick = snapshot.lastTick;
  const [c0, c1, c2, c3] = snapshot.cuts;
  const bin = tick < c0 ? 0 : tick < c1 ? 1 : tick < c2 ? 2 : tick < c3 ? 3 : 4;
  return { bin, seconds };
}

export type SwapAvailability = { ok: true } | { ok: false; reason: string };

/** The deployed helper swaps to the price limit when the pool is empty, which would wreck the next epoch's grid. */
export function swapAvailability(snapshot: LaneSnapshot | undefined, chainNow: number): SwapAvailability {
  if (!snapshot) return { ok: false, reason: 'Loading live pool state…' };
  if (snapshot.pool.liquidity === 0n) return { ok: false, reason: 'The pool has no active liquidity right now, so a swap would run to the price limit. Swaps open when an epoch with live positions is ACTIVE.' };
  if (snapshot.phase !== 'ACTIVE') return { ok: false, reason: `The epoch is ${snapshot.phase}; the hook only meters swaps while it is ACTIVE.` };
  if (chainNow >= snapshot.observationEndsAt) return { ok: false, reason: 'The observation window has ended; anyone can now close and finalize the epoch.' };
  return { ok: true };
}
