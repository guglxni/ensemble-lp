import type { Abi, Address, Hex, PublicClient } from 'viem';
import { mockErc20Abi, poolManagerAbi } from '../abis/generated';
import type { OpenLane } from './addresses';
import { openHookAbi } from './addresses';
import { findFunction } from './calls';
import { addressFromCohortEntry, addressList, bigintList, bytes32, field, normalizeRoster, numberField, phaseOf } from './epochParse';
import { decodeSlot0, decodeUint128, fiveBinCuts, poolLiquiditySlot, poolStateSlot, type PhaseName } from './protocol';

const ZERO_HASH = `0x${'0'.repeat(64)}` as Hex;
const COHORT_CAP = 32;
const INDEXED_COHORT = [
  ['cohortLength', 'cohortAt'],
  ['registeredCount', 'registeredAt'],
  ['forecasterCount', 'forecasterAt'],
  ['curatorCount', 'curatorAt'],
] as const;

export interface CohortMember {
  address: Address;
  weight: bigint | null;
  commitment: Hex;
  committed: boolean;
  revealed: boolean;
  valid: boolean;
  scored: boolean;
  qWad: bigint[];
  score: bigint | null;
  oldWeight: bigint | null;
  newWeight: bigint | null;
}

export interface PoolKeyView {
  currency0: Address;
  currency1: Address;
  fee: number;
  tickSpacing: number;
  hooks: Address;
}

export interface OpenEpoch {
  phase: PhaseName;
  epoch: number;
  openingReferenceTick: number;
  openedAt: number;
  commitDeadline: number;
  revealDeadline: number;
  activationDeadline: number;
  fixedCloseCap: number;
  observationInitialized: boolean;
  observationStartedAt: number;
  observationEndsAt: number;
  lastObservedAt: number;
  lastTick: number;
  swapCount: number;
  gridHash: Hex;
  rosterHash: Hex;
  configHash: Hex;
  tickSpacing: number;
  centralHalfWidth: number;
  cuts: [number, number, number, number] | null;
  cohort: CohortMember[];
  cohortTruncated: boolean;
  poolId: Hex | null;
  pool: { tick: number; sqrtPriceX96: bigint; liquidity: bigint } | null;
  poolKey: PoolKeyView | null;
  token0: Address | null;
  token1: Address | null;
  symbols: { token0: string; token1: string };
  self: CohortMember | null;
  epochScore: bigint[] | null;
  balances: { wallet0: bigint; wallet1: bigint; allowance0: bigint; allowance1: bigint } | null;
  block: { number: bigint; timestamp: number };
  fetchedAtMs: number;
  hasBeginReveal: boolean;
  hasLockCohort: boolean;
  hasRequestClose: boolean;
}

type Read = { status: string; result?: unknown };

function succeeded(read: Read | undefined): unknown {
  return read?.status === 'success' ? read.result : undefined;
}

function asAddress(value: unknown): Address | null {
  return addressFromCohortEntry(value);
}

function poolKeyOf(value: unknown): PoolKeyView | null {
  const currency0 = asAddress(field(value, 'currency0'));
  const currency1 = asAddress(field(value, 'currency1'));
  const hooks = asAddress(field(value, 'hooks'));
  if (!currency0 || !currency1 || !hooks) return null;
  return { currency0, currency1, fee: numberField(field(value, 'fee')), tickSpacing: numberField(field(value, 'tickSpacing')), hooks };
}

function memberFrom(address: Address, weight: bigint | null, forecast: unknown, score: unknown): CohortMember {
  const commitment = bytes32(field(forecast, 'commitment') ?? (Array.isArray(forecast) ? forecast[0] : undefined));
  const qRaw = field(forecast, 'qWad') ?? (Array.isArray(forecast) ? forecast[1] : undefined);
  const revealed = Boolean(field(forecast, 'revealed') ?? (Array.isArray(forecast) ? forecast[2] : false));
  const valid = Boolean(field(forecast, 'valid') ?? (Array.isArray(forecast) ? forecast[3] : false));
  const scored = Boolean(field(forecast, 'scored') ?? (Array.isArray(forecast) ? forecast[4] : false));
  const available = Boolean(field(score, 'available') ?? (Array.isArray(score) ? score[0] : false));
  const scoreValue = field(score, 'score') ?? (Array.isArray(score) ? score[1] : undefined);
  return {
    address,
    weight,
    commitment,
    committed: BigInt(commitment) !== 0n,
    revealed,
    valid,
    scored,
    qWad: bigintList(qRaw),
    score: available && typeof scoreValue === 'bigint' ? scoreValue : null,
    oldWeight: available && typeof field(score, 'oldWeight') === 'bigint' ? field(score, 'oldWeight') as bigint : null,
    newWeight: available && typeof field(score, 'newWeight') === 'bigint' ? field(score, 'newWeight') as bigint : null,
  };
}

async function cohortAddresses(client: PublicClient, abi: Abi, hook: Address, blockNumber: bigint, epoch: number): Promise<{ addresses: Address[]; weights: bigint[]; hash: Hex; truncated: boolean }> {
  if (findFunction(abi, 'getParticipants')) {
    const result = await client.readContract({ address: hook, abi, functionName: 'getParticipants', args: [BigInt(epoch)], blockNumber });
    const all = addressList(result);
    return { addresses: all.slice(0, COHORT_CAP), weights: [], hash: ZERO_HASH, truncated: all.length > COHORT_CAP };
  }
  if (findFunction(abi, 'getRoster')) {
    const result = await client.readContract({ address: hook, abi, functionName: 'getRoster', blockNumber });
    const roster = normalizeRoster(result);
    return { addresses: roster.addresses.slice(0, COHORT_CAP), weights: roster.weights, hash: roster.hash, truncated: roster.addresses.length > COHORT_CAP };
  }
  for (const [lengthName, atName] of INDEXED_COHORT) {
    if (!findFunction(abi, lengthName) || !findFunction(abi, atName)) continue;
    const length = numberField(await client.readContract({ address: hook, abi, functionName: lengthName, blockNumber }));
    const count = Math.min(length, COHORT_CAP);
    if (count <= 0) return { addresses: [], weights: [], hash: ZERO_HASH, truncated: length > COHORT_CAP };
    const reads = await client.multicall({
      blockNumber,
      allowFailure: true,
      contracts: Array.from({ length: count }, (_, index) => ({ address: hook, abi, functionName: atName, args: [BigInt(index)] })),
    });
    const addresses = (reads as Read[]).map((read) => addressFromCohortEntry(succeeded(read))).filter((item): item is Address => item !== null);
    return { addresses, weights: [], hash: ZERO_HASH, truncated: length > COHORT_CAP };
  }
  return { addresses: [], weights: [], hash: ZERO_HASH, truncated: false };
}

/** One block-consistent read of the open-roster hook. Throws if getState is missing or has no phase. */
export async function fetchOpenEpoch(client: PublicClient, lane: OpenLane, account?: Address): Promise<OpenEpoch> {
  if (!lane.hook) throw new Error('Not deployed yet.');
  const abi = openHookAbi as unknown as Abi;
  if (!findFunction(abi, 'getState')) throw new Error('The open-roster ABI has no getState. No epoch was assumed.');
  const block = await client.getBlock({ blockTag: 'latest' });
  const blockNumber = block.number ?? 0n;
  const calls: { address: Address; abi: Abi; functionName: string; args?: readonly unknown[] }[] = [
    { address: lane.hook, abi, functionName: 'getState' },
  ];
  for (const name of ['getConfig', 'poolKey', 'poolId'] as const) {
    if (findFunction(abi, name)) calls.push({ address: lane.hook, abi, functionName: name });
  }
  const first = await client.multicall({ blockNumber, allowFailure: true, contracts: calls }) as Read[];
  const byName = new Map(calls.map((call, index) => [call.functionName, first[index]]));
  const state = succeeded(byName.get('getState'));
  if (!state) throw new Error('getState failed.');
  const phase = phaseOf(field(state, 'phase') ?? (Array.isArray(state) ? state[0] : undefined));
  if (!phase) throw new Error('getState returned no phase.');
  const config = succeeded(byName.get('getConfig'));
  const poolKey = poolKeyOf(succeeded(byName.get('poolKey')));
  const poolId = bytes32(succeeded(byName.get('poolId')) ?? lane.poolId);
  const tickSpacing = numberField(field(config, 'tickSpacing'));
  const halfWidth = numberField(field(config, 'centralHalfWidth'));
  const openingReferenceTick = numberField(field(state, 'openingReferenceTick'));
  let cuts: OpenEpoch['cuts'] = null;
  try {
    if (tickSpacing > 0 && halfWidth > 0) cuts = fiveBinCuts(openingReferenceTick, tickSpacing, halfWidth);
  } catch {
    cuts = null;
  }
  const epoch = numberField(field(state, 'epoch'));
  const roster = await cohortAddresses(client, abi, lane.hook, blockNumber, epoch);
  const token0 = lane.token0 ?? poolKey?.currency0 ?? null;
  const token1 = lane.token1 ?? poolKey?.currency1 ?? null;
  const people = [...roster.addresses];
  if (account && !people.some((item) => item.toLowerCase() === account.toLowerCase())) people.push(account);
  const detailCalls: { address: Address; abi: Abi; functionName: string; args?: readonly unknown[] }[] = [];
  if (findFunction(abi, 'getForecast')) {
    for (const person of people) detailCalls.push({ address: lane.hook, abi, functionName: 'getForecast', args: [BigInt(epoch), person] });
  }
  const scoreFn = findFunction(abi, 'getForecasterScore') ? 'getForecasterScore' : findFunction(abi, 'getCuratorScore') ? 'getCuratorScore' : null;
  if (scoreFn) {
    for (const person of people) detailCalls.push({ address: lane.hook, abi, functionName: scoreFn, args: [BigInt(epoch), person] });
  }
  if (findFunction(abi, 'getEpochScore')) detailCalls.push({ address: lane.hook, abi, functionName: 'getEpochScore', args: [BigInt(epoch)] });
  const manager = lane.poolManager;
  if (manager && poolId !== ZERO_HASH) {
    detailCalls.push({ address: manager, abi: poolManagerAbi as unknown as Abi, functionName: 'extsload', args: [poolStateSlot(poolId)] });
    detailCalls.push({ address: manager, abi: poolManagerAbi as unknown as Abi, functionName: 'extsload', args: [poolLiquiditySlot(poolId)] });
  }
  const erc20 = mockErc20Abi as unknown as Abi;
  if (token0) detailCalls.push({ address: token0, abi: erc20, functionName: 'symbol' });
  if (token1) detailCalls.push({ address: token1, abi: erc20, functionName: 'symbol' });
  if (account && token0) detailCalls.push({ address: token0, abi: erc20, functionName: 'balanceOf', args: [account] });
  if (account && token1) detailCalls.push({ address: token1, abi: erc20, functionName: 'balanceOf', args: [account] });
  if (account && token0 && lane.publicRouter) detailCalls.push({ address: token0, abi: erc20, functionName: 'allowance', args: [account, lane.publicRouter] });
  if (account && token1 && lane.publicRouter) detailCalls.push({ address: token1, abi: erc20, functionName: 'allowance', args: [account, lane.publicRouter] });
  const second = detailCalls.length ? await client.multicall({ blockNumber, allowFailure: true, contracts: detailCalls }) as Read[] : [];
  const sameArgs = (left: readonly unknown[] | undefined, right: readonly unknown[] | undefined) => {
    const a = left ?? [];
    const b = right ?? [];
    return a.length === b.length && a.every((item, index) => item === b[index]);
  };
  const take = (address: Address, name: string, args?: readonly unknown[]) => {
    const index = detailCalls.findIndex((call) => call.address.toLowerCase() === address.toLowerCase() && call.functionName === name && sameArgs(call.args, args));
    return index >= 0 ? succeeded(second[index]) : undefined;
  };
  const textOf = (value: unknown, fallback: string) => (typeof value === 'string' && value ? value : fallback);
  const hook = lane.hook;
  const cohort = roster.addresses.map((address, index) => memberFrom(
    address,
    roster.weights[index] ?? null,
    take(hook, 'getForecast', [BigInt(epoch), address]),
    scoreFn ? take(hook, scoreFn, [BigInt(epoch), address]) : undefined,
  ));
  const self = account ? memberFrom(account, cohort.find((row) => row.address.toLowerCase() === account.toLowerCase())?.weight ?? null, take(hook, 'getForecast', [BigInt(epoch), account]), scoreFn ? take(hook, scoreFn, [BigInt(epoch), account]) : undefined) : null;
  const scoreRecord = take(hook, 'getEpochScore', [BigInt(epoch)]);
  const yWad = bigintList(field(scoreRecord, 'yWad') ?? (Array.isArray(scoreRecord) ? scoreRecord[1] : undefined));
  const slot = manager ? take(manager, 'extsload', [poolStateSlot(poolId)]) : undefined;
  const liquidityWord = manager ? take(manager, 'extsload', [poolLiquiditySlot(poolId)]) : undefined;
  const decoded = typeof slot === 'string' ? decodeSlot0(slot as Hex) : null;
  const wallet0 = token0 && account ? take(token0, 'balanceOf', [account]) : undefined;
  const wallet1 = token1 && account ? take(token1, 'balanceOf', [account]) : undefined;
  const allowance0 = token0 && account && lane.publicRouter ? take(token0, 'allowance', [account, lane.publicRouter]) : undefined;
  const allowance1 = token1 && account && lane.publicRouter ? take(token1, 'allowance', [account, lane.publicRouter]) : undefined;
  return {
    phase,
    epoch,
    openingReferenceTick,
    openedAt: numberField(field(state, 'openedAt')),
    commitDeadline: numberField(field(state, 'commitDeadline')),
    revealDeadline: numberField(field(state, 'revealDeadline')),
    activationDeadline: numberField(field(state, 'activationDeadline')),
    fixedCloseCap: numberField(field(state, 'fixedCloseCap')),
    observationInitialized: Boolean(field(state, 'observationInitialized')),
    observationStartedAt: numberField(field(state, 'observationStartedAt')),
    observationEndsAt: numberField(field(state, 'observationEndsAt')),
    lastObservedAt: numberField(field(state, 'lastObservedAt')),
    lastTick: numberField(field(state, 'lastTick')),
    swapCount: numberField(field(state, 'observationSwapCount')),
    gridHash: bytes32(field(state, 'gridHash')),
    rosterHash: roster.hash !== ZERO_HASH ? roster.hash : bytes32(field(state, 'rosterHash')),
    configHash: bytes32(field(state, 'configHash')),
    tickSpacing,
    centralHalfWidth: halfWidth,
    cuts,
    poolId: poolId === ZERO_HASH ? null : poolId,
    cohort,
    cohortTruncated: roster.truncated,
    pool: decoded ? { tick: decoded.tick, sqrtPriceX96: decoded.sqrtPriceX96, liquidity: typeof liquidityWord === 'string' ? decodeUint128(liquidityWord as Hex) : 0n } : null,
    poolKey,
    token0,
    token1,
    symbols: {
      token0: textOf(token0 ? take(token0, 'symbol') : undefined, 'token0'),
      token1: textOf(token1 ? take(token1, 'symbol') : undefined, 'token1'),
    },
    self,
    epochScore: Boolean(field(scoreRecord, 'available')) && yWad.length === 5 ? yWad : null,
    balances: account && token0 && token1 ? {
      wallet0: typeof wallet0 === 'bigint' ? wallet0 : 0n,
      wallet1: typeof wallet1 === 'bigint' ? wallet1 : 0n,
      allowance0: typeof allowance0 === 'bigint' ? allowance0 : 0n,
      allowance1: typeof allowance1 === 'bigint' ? allowance1 : 0n,
    } : null,
    block: { number: blockNumber, timestamp: Number(block.timestamp) },
    fetchedAtMs: Date.now(),
    hasBeginReveal: Boolean(findFunction(abi, 'beginReveal')),
    hasLockCohort: Boolean(findFunction(abi, 'lockCohort')),
    hasRequestClose: Boolean(findFunction(abi, 'requestClose')),
  };
}
