import { getAddress, isAddress, type Address, type Hex } from 'viem';
import { PHASES, type PhaseName } from './protocol';

const ZERO_ADDRESS = '0x0000000000000000000000000000000000000000';
const ZERO_HASH = `0x${'0'.repeat(64)}` as Hex;

export interface NormalizedRoster {
  addresses: Address[];
  weights: bigint[];
  hash: Hex;
}

export function addressList(value: unknown): Address[] {
  if (!Array.isArray(value)) return [];
  const found: Address[] = [];
  for (const item of value) {
    const address = addressFromCohortEntry(item);
    if (!address || address.toLowerCase() === ZERO_ADDRESS) continue;
    if (!found.some((existing) => existing.toLowerCase() === address.toLowerCase())) found.push(address);
  }
  return found;
}

export function addressFromCohortEntry(value: unknown): Address | null {
  if (typeof value === 'string' && isAddress(value, { strict: false }) && value.toLowerCase() !== ZERO_ADDRESS) {
    return getAddress(value.toLowerCase() as Address);
  }
  if (value && typeof value === 'object') {
    const record = value as Record<string, unknown>;
    return addressFromCohortEntry(record.curator ?? record.account ?? record.forecaster ?? record.wallet ?? record.addr);
  }
  return null;
}

export function bigintList(value: unknown): bigint[] {
  if (!Array.isArray(value)) return [];
  return value.filter((item): item is bigint => typeof item === 'bigint');
}

export function bytes32(value: unknown): Hex {
  return typeof value === 'string' && /^0x[0-9a-fA-F]{64}$/.test(value) ? value as Hex : ZERO_HASH;
}

export function normalizeRoster(result: unknown): NormalizedRoster {
  if (Array.isArray(result) && result.length > 0 && result.every((item) => typeof item === 'string')) {
    return { addresses: addressList(result), weights: [], hash: ZERO_HASH };
  }
  if (Array.isArray(result)) {
    const named = result as unknown as { curators?: unknown; cohort?: unknown; weights?: unknown; hash?: unknown; rosterHash?: unknown };
    return {
      addresses: addressList(named.curators ?? named.cohort ?? result[0]),
      weights: bigintList(named.weights ?? result[1]),
      hash: bytes32(named.hash ?? named.rosterHash ?? result[2]),
    };
  }
  if (result && typeof result === 'object') {
    const named = result as Record<string, unknown>;
    return {
      addresses: addressList(named.curators ?? named.cohort ?? named.addresses),
      weights: bigintList(named.weights),
      hash: bytes32(named.hash ?? named.rosterHash),
    };
  }
  return { addresses: [], weights: [], hash: ZERO_HASH };
}

export function phaseOf(value: unknown): PhaseName | null {
  const index = typeof value === 'bigint' ? Number(value) : typeof value === 'number' ? value : -1;
  return PHASES[index] ?? null;
}

export function numberField(value: unknown): number {
  if (typeof value === 'bigint') return Number(value);
  if (typeof value === 'number' && Number.isFinite(value)) return value;
  return 0;
}

export function field(result: unknown, name: string): unknown {
  if (result && typeof result === 'object' && name in result) return (result as Record<string, unknown>)[name];
  return undefined;
}
