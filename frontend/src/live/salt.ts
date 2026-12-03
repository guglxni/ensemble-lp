import { bytesToHex, type Hex } from 'viem';

export interface StoredReveal {
  salt: Hex;
  bins: string[];
  commitment: Hex;
}

export function randomSalt(fill: (bytes: Uint8Array) => void = (bytes) => { crypto.getRandomValues(bytes as unknown as Uint8Array<ArrayBuffer>); }): Hex {
  const bytes = new Uint8Array(32);
  fill(bytes);
  return bytesToHex(bytes);
}

export function saltFromHex(value: string): Hex {
  const trimmed = value.trim();
  if (!/^0x[0-9a-fA-F]{64}$/.test(trimmed)) throw new Error('A salt is 32 bytes, written as 0x and 64 hex characters.');
  return trimmed.toLowerCase() as Hex;
}

export function revealStorageKey(chainId: number, hook: string, epoch: number, account: string): string {
  return `ensemblelp.reveal.${chainId}.${hook.toLowerCase()}.${epoch}.${account.toLowerCase()}`;
}

export function readStoredReveal(storage: Pick<Storage, 'getItem'>, key: string): StoredReveal | null {
  const raw = storage.getItem(key);
  if (!raw) return null;
  try {
    const parsed = JSON.parse(raw) as Partial<StoredReveal>;
    if (!parsed.salt || !parsed.commitment || !Array.isArray(parsed.bins) || parsed.bins.length !== 5) return null;
    return { salt: saltFromHex(parsed.salt), commitment: saltFromHex(parsed.commitment), bins: parsed.bins.map(String) };
  } catch {
    return null;
  }
}

export function writeStoredReveal(storage: Pick<Storage, 'setItem'>, key: string, record: StoredReveal): void {
  storage.setItem(key, JSON.stringify(record));
}
