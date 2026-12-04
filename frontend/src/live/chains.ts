import { fallback, http, type Chain, type Transport } from 'viem';
import { baseSepolia, sepolia, unichainSepolia } from 'viem/chains';

// Public RPCs only (no keys). Several per chain because public endpoints are load balanced and occasionally stale.
export const DEFAULT_RPCS: Record<number, string[]> = {
  [sepolia.id]: ['https://ethereum-sepolia-rpc.publicnode.com', 'https://sepolia.drpc.org', 'https://1rpc.io/sepolia'],
  [baseSepolia.id]: ['https://sepolia.base.org', 'https://base-sepolia-rpc.publicnode.com', 'https://base-sepolia.drpc.org'],
  [unichainSepolia.id]: ['https://sepolia.unichain.org', 'https://unichain-sepolia-rpc.publicnode.com', 'https://unichain-sepolia.drpc.org'],
};

export const LANE_CHAINS: Record<string, Chain> = {
  'ethereum-sepolia': sepolia,
  'base-sepolia': baseSepolia,
  'unichain-sepolia': unichainSepolia,
};

export const SUPPORTED_CHAINS = [baseSepolia, unichainSepolia, sepolia] as const;

/** `VITE_RPC_<chainId>` (comma separated) replaces the defaults, e.g. to point the app at a local Anvil fork. */
export function rpcUrls(chainId: number, env: Record<string, string | undefined> = (import.meta as { env?: Record<string, string | undefined> }).env ?? {}): string[] {
  const override = env[`VITE_RPC_${chainId}`];
  if (override && override.trim()) return override.split(',').map((url) => url.trim()).filter((url) => /^https?:\/\//.test(url));
  return DEFAULT_RPCS[chainId] ?? [];
}

export function transportFor(chainId: number): Transport {
  const urls = rpcUrls(chainId);
  return fallback(urls.map((url) => http(url, { retryCount: 2, retryDelay: 400, timeout: 12_000, batch: { wait: 16 } })), { rank: false, retryCount: 1 });
}

export function chainById(chainId: number): Chain | undefined {
  return SUPPORTED_CHAINS.find((chain) => chain.id === chainId);
}

/** Every origin the browser will contact for chain reads; hosted CSPs must allow these in connect-src. */
export function rpcOrigins(): string[] {
  return [...new Set(SUPPORTED_CHAINS.flatMap((chain) => rpcUrls(chain.id).map((url) => new URL(url).origin)))];
}
