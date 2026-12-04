import { encodeAbiParameters, encodePacked, hexToBigInt, keccak256, toBytes, type Address, type Hex } from 'viem';

// Mirrors of on-chain constants and pure helpers. Each one names the Solidity it reproduces; protocol.test.ts pins
// them against the source text and known retained values.

/** EnsembleTypes.sol: FORECAST_DOMAIN = keccak256("ENSEMBLELP_OCCUPANCY_V1") */
export const FORECAST_DOMAIN = keccak256(toBytes('ENSEMBLELP_OCCUPANCY_V1'));
/** DirectPositionRegistry.sol: CENTER_GRID_DOMAIN = keccak256("ENSEMBLELP_HOOK3_K1_CENTER_GRID_V1") */
export const CENTER_GRID_DOMAIN = keccak256(toBytes('ENSEMBLELP_HOOK3_K1_CENTER_GRID_V1'));
/** TestnetDemo.s.sol: sourceIdentity for owner-supplied demo marks. */
export const TESTNET_MARK_SOURCE = keccak256(toBytes('testnet-owner-marks-v1'));

export const PHASES = ['IDLE', 'COMMIT', 'REVEAL', 'ACTIVE', 'CLOSING', 'FINALIZED'] as const;
export type PhaseName = (typeof PHASES)[number];
export const FINALIZE_REASONS = ['NONE', 'NO_APPLIED_FORECAST', 'OBSERVATION_COMPLETE'] as const;
export const AGGREGATE_REASONS = ['NONE', 'NO_APPLIED_FORECAST', 'SINGLE_VALID', 'TWO_VALID'] as const;

export const WAD = 10n ** 18n;
/** ForecastValidation minimum bin weight: 1e-6 WAD. */
export const BIN_FLOOR = 10n ** 12n;
export const MIN_TICK = -887272;
export const MAX_TICK = 887272;

/** ForecastValidation.commitment(chainId, hook, poolId, epoch, openingReferenceTick, gridHash, rosterHash, curator, qWad, salt) */
export function forecastCommitment(input: {
  chainId: number | bigint;
  hook: Address;
  poolId: Hex;
  epoch: number | bigint;
  openingReferenceTick: number;
  gridHash: Hex;
  rosterHash: Hex;
  curator: Address;
  qWad: readonly bigint[];
  salt: Hex;
}): Hex {
  if (input.qWad.length !== 5) throw new Error('qWad must have five entries');
  return keccak256(encodeAbiParameters(
    [
      { type: 'bytes32' }, { type: 'uint256' }, { type: 'address' }, { type: 'bytes32' }, { type: 'uint256' },
      { type: 'int24' }, { type: 'bytes32' }, { type: 'bytes32' }, { type: 'address' }, { type: 'uint256[5]' }, { type: 'bytes32' },
    ],
    [
      FORECAST_DOMAIN, BigInt(input.chainId), input.hook, input.poolId, BigInt(input.epoch), input.openingReferenceTick,
      input.gridHash, input.rosterHash, input.curator, input.qWad as unknown as readonly [bigint, bigint, bigint, bigint, bigint], input.salt,
    ],
  ));
}

/** DirectPositionRegistry.centerGridHash(chainId, poolId, openingTick, tickSpacing, halfWidth) */
export function centerGridHash(chainId: number | bigint, poolId: Hex, openingTick: number, tickSpacing: number, halfWidth: number): Hex {
  return keccak256(encodeAbiParameters(
    [{ type: 'bytes32' }, { type: 'uint256' }, { type: 'bytes32' }, { type: 'int24' }, { type: 'int24' }, { type: 'int24' }],
    [CENTER_GRID_DOMAIN, BigInt(chainId), poolId, openingTick, tickSpacing, halfWidth],
  ));
}

/** Solidity signed division truncates toward zero; Math.trunc reproduces it for int32 ranges. */
const sdiv = (a: number, b: number) => Math.trunc(a / b);

/** DirectPositionRegistry.centerReferenceTick */
export function centerReferenceTick(openingTick: number, tickSpacing: number, halfWidth: number): number {
  if (tickSpacing <= 0 || halfWidth <= 0 || halfWidth % tickSpacing !== 0) throw new Error('InvalidCenterGeometry');
  let reference = sdiv(openingTick, tickSpacing) * tickSpacing;
  if (openingTick < 0 && openingTick % tickSpacing !== 0) reference -= tickSpacing;
  return reference;
}

/** DirectPositionRegistry.fiveBinTailBounds */
export function fiveBinTailBounds(tickSpacing: number): [number, number] {
  return [sdiv(MIN_TICK, tickSpacing) * tickSpacing, sdiv(MAX_TICK, tickSpacing) * tickSpacing];
}

/** DirectPositionRegistry.fiveBinCuts: the four interior boundaries of the five occupancy bins. */
export function fiveBinCuts(openingTick: number, tickSpacing: number, halfWidth: number): [number, number, number, number] {
  const reference = centerReferenceTick(openingTick, tickSpacing, halfWidth);
  const cuts: [number, number, number, number] = [reference - 3 * halfWidth, reference - halfWidth, reference + halfWidth, reference + 3 * halfWidth];
  const [tailLower, tailUpper] = fiveBinTailBounds(tickSpacing);
  if (cuts[0] < MIN_TICK || cuts[3] > MAX_TICK || tailLower >= cuts[0] || cuts[3] >= tailUpper || cuts.some((cut) => cut % tickSpacing !== 0)) {
    throw new Error('InvalidCenterGeometry');
  }
  return cuts;
}

/** OccupancyMath.binForTick: lower-inclusive bins, so a tick equal to a cut belongs to the bin above it. */
export function binForTick(tick: number, cuts: readonly [number, number, number, number]): 0 | 1 | 2 | 3 | 4 {
  if (tick < cuts[0]) return 0;
  if (tick < cuts[1]) return 1;
  if (tick < cuts[2]) return 2;
  if (tick < cuts[3]) return 3;
  return 4;
}

// --- PoolManager storage (v4-core StateLibrary) -------------------------------------------------------------

const POOLS_SLOT = 6n;
const LIQUIDITY_OFFSET = 3n;
const POSITIONS_OFFSET = 6n;

export function poolStateSlot(poolId: Hex): Hex {
  return keccak256(encodePacked(['bytes32', 'uint256'], [poolId, POOLS_SLOT]));
}

export function poolLiquiditySlot(poolId: Hex): Hex {
  return `0x${(hexToBigInt(poolStateSlot(poolId)) + LIQUIDITY_OFFSET).toString(16).padStart(64, '0')}`;
}

/** Position.calculatePositionKey = keccak256(abi.encodePacked(owner, tickLower, tickUpper, salt)) */
export function positionKey(owner: Address, tickLower: number, tickUpper: number, salt: Hex): Hex {
  return keccak256(encodePacked(['address', 'int24', 'int24', 'bytes32'], [owner, tickLower, tickUpper, salt]));
}

export function positionInfoSlot(poolId: Hex, key: Hex): Hex {
  const mapping = hexToBigInt(poolStateSlot(poolId)) + POSITIONS_OFFSET;
  return keccak256(encodePacked(['bytes32', 'uint256'], [key, mapping]));
}

/** Slot0 packing: sqrtPriceX96 (160) | tick (int24) | protocolFee (24) | lpFee (24). */
export function decodeSlot0(word: Hex): { sqrtPriceX96: bigint; tick: number; protocolFee: number; lpFee: number } {
  const value = hexToBigInt(word);
  const sqrtPriceX96 = value & ((1n << 160n) - 1n);
  const rawTick = Number((value >> 160n) & 0xffffffn);
  const tick = rawTick >= 0x800000 ? rawTick - 0x1000000 : rawTick;
  return { sqrtPriceX96, tick, protocolFee: Number((value >> 184n) & 0xffffffn), lpFee: Number((value >> 208n) & 0xffffffn) };
}

export function decodeUint128(word: Hex): bigint {
  return hexToBigInt(word) & ((1n << 128n) - 1n);
}

/** Price of token0 in token1 at a tick (both 18-decimal demo tokens), as a float for display only. */
export function priceAtTick(tick: number): number {
  return 1.0001 ** tick;
}

// --- Exact decimal <-> WAD -----------------------------------------------------------------------------------

export function wadToDecimal(value: bigint): string {
  const negative = value < 0n;
  const abs = negative ? -value : value;
  const whole = abs / WAD;
  const fraction = (abs % WAD).toString().padStart(18, '0').replace(/0+$/, '');
  return `${negative ? '-' : ''}${whole}${fraction ? `.${fraction}` : ''}`;
}

export function decimalToWadStrict(value: string): bigint {
  if (!/^(?:0|[1-9]\d*)(?:\.\d{1,18})?$/.test(value)) throw new Error('Enter a plain decimal with at most 18 fractional digits.');
  const [whole = '0', fraction = ''] = value.split('.');
  return BigInt(whole) * WAD + BigInt((fraction + '0'.repeat(18)).slice(0, 18));
}

/** ForecastValidation.validate domain: five positive bins, each at least 1e-6, summing to exactly 1e18. */
export function validateQWad(qWad: readonly bigint[]): string | null {
  if (qWad.length !== 5) return 'Exactly five bins are required.';
  if (qWad.some((value) => value < BIN_FLOOR)) return 'Every bin must be at least 0.000001.';
  if (qWad.reduce((sum, value) => sum + value, 0n) !== WAD) return 'The five bins must sum exactly to 1.';
  return null;
}
