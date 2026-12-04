import { BIN_FLOOR, decimalToWadStrict, validateQWad, wadToDecimal, WAD } from './protocol';

export const BIN_LABELS = ['Far below', 'Below', 'Centre', 'Above', 'Far above'] as const;
export type BinLabel = (typeof BIN_LABELS)[number];

export const EVEN_BINS = ['0.2', '0.2', '0.2', '0.2', '0.2'] as const;
export const CENTRE_BINS = ['0.05', '0.15', '0.6', '0.15', '0.05'] as const;

export interface ParsedBins {
  qWad: bigint[] | null;
  error: string | null;
}

export function parseBins(text: readonly string[]): ParsedBins {
  if (text.length !== 5) return { qWad: null, error: 'Exactly five bins are required.' };
  const qWad: bigint[] = [];
  for (let index = 0; index < 5; index += 1) {
    try {
      qWad.push(decimalToWadStrict((text[index] ?? '').trim()));
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Enter a plain decimal.';
      return { qWad: null, error: `${BIN_LABELS[index]}: ${message}` };
    }
  }
  return { qWad, error: validateQWad(qWad) };
}

/** Put whatever is left of 1 into `index`, leaving the other four bins unchanged. */
export function balanceBin(values: readonly string[], index: number): string[] | null {
  if (values.length !== 5 || index < 0 || index > 4) return null;
  let sum = 0n;
  for (let cursor = 0; cursor < 5; cursor += 1) {
    if (cursor === index) continue;
    let wad: bigint;
    try {
      wad = decimalToWadStrict((values[cursor] ?? '').trim());
    } catch {
      return null;
    }
    if (wad < BIN_FLOOR) return null;
    sum += wad;
  }
  const remainder = WAD - sum;
  if (remainder < BIN_FLOOR) return null;
  const next = [...values];
  next[index] = wadToDecimal(remainder);
  return next;
}

export function binShare(value: string): number {
  try {
    return Number(decimalToWadStrict(value.trim())) / Number(WAD);
  } catch {
    return 0;
  }
}
