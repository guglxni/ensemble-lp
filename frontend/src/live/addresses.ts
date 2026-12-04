import { getAddress, isAddress, type Address, type Hex } from 'viem';
import { baseSepolia, sepolia, unichainSepolia } from 'viem/chains';
import { DEPLOYMENTS } from '../data/deployments';
import { openHookAbi, openRosterDeployments, openRosterMeta, publicRouterAbi } from './openRoster.generated';
import type { OpenDeploymentFields } from './openRosterTypes';

/** Finalized v1 hooks. Commit and reveal must never be sent here. */
export const V1_FINALIZED_HOOKS = [
  { chainId: sepolia.id, slug: 'ethereum-sepolia', name: 'Ethereum Sepolia', hook: '0xD519E52279248fa5D1e64B9201535C295fBB8040' },
  { chainId: baseSepolia.id, slug: 'base-sepolia', name: 'Base Sepolia', hook: '0x26E1868D9A037C642DC85e9f96874Bb9858d4040' },
  { chainId: unichainSepolia.id, slug: 'unichain-sepolia', name: 'Unichain Sepolia', hook: '0xecAC20969ABf12542B1B5F28aF4931f3bE464040' },
] as const;

/**
 * Base public router from an earlier lane. It is used only when an open-roster deployment
 * file in the open-roster worktree contains this exact value.
 */
export const BASE_PUBLIC_ROUTER_CANDIDATE = '0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7' as const;

export const LIVE_CHAIN_IDS = [sepolia.id, baseSepolia.id, unichainSepolia.id] as const;
export type LiveChainId = (typeof LIVE_CHAIN_IDS)[number];
export type OpenLaneSlug = 'ethereum-sepolia' | 'base-sepolia' | 'unichain-sepolia';

export interface FaucetLink {
  label: string;
  href: string;
}

export const FAUCETS: Record<OpenLaneSlug, readonly FaucetLink[]> = {
  'ethereum-sepolia': [
    { label: 'Alchemy Ethereum Sepolia faucet', href: 'https://www.alchemy.com/faucets/ethereum-sepolia' },
    { label: 'Google Cloud Web3 Sepolia faucet', href: 'https://cloud.google.com/application/web3/faucet/ethereum/sepolia' },
    { label: 'PoW faucet', href: 'https://sepolia-faucet.pk910.de/' },
  ],
  'base-sepolia': [
    { label: 'Coinbase Developer Platform faucet', href: 'https://portal.cdp.coinbase.com/onchain-tools/faucet' },
    { label: 'Alchemy Base Sepolia faucet', href: 'https://www.alchemy.com/faucets/base-sepolia' },
  ],
  'unichain-sepolia': [
    { label: 'Superchain faucet', href: 'https://console.optimism.io/faucet' },
    { label: 'QuickNode Unichain Sepolia faucet', href: 'https://faucet.quicknode.com/unichain/sepolia' },
  ],
};

const LANE_COPY: Record<OpenLaneSlug, { name: string; short: string; chainId: LiveChainId }> = {
  'ethereum-sepolia': { name: 'Ethereum Sepolia', short: 'Ethereum', chainId: sepolia.id },
  'base-sepolia': { name: 'Base Sepolia', short: 'Base', chainId: baseSepolia.id },
  'unichain-sepolia': { name: 'Unichain Sepolia', short: 'Unichain', chainId: unichainSepolia.id },
};

export interface OpenLane {
  slug: OpenLaneSlug;
  chainId: LiveChainId;
  name: string;
  short: string;
  explorer: string;
  faucets: readonly FaucetLink[];
  hook: Address | null;
  publicRouter: Address | null;
  poolManager: Address | null;
  poolId: Hex | null;
  token0: Address | null;
  token1: Address | null;
  epoch: number | null;
  commitDeadline: number | null;
  revealDeadline: number | null;
  observationEndsAt: number | null;
  deploymentSource: string | null;
  routerSource: string | null;
}

export function parseAddress(value: string | null | undefined): Address | null {
  if (!value || !isAddress(value, { strict: false })) return null;
  try {
    return getAddress(value.toLowerCase() as Address);
  } catch {
    return null;
  }
}

export function parseBytes32(value: string | null | undefined): Hex | null {
  if (!value || !/^0x[0-9a-fA-F]{64}$/.test(value)) return null;
  return value as Hex;
}

export function isFinalizedV1Hook(address: string | null | undefined): boolean {
  if (!address) return false;
  const lower = address.toLowerCase();
  return V1_FINALIZED_HOOKS.some((lane) => lane.hook.toLowerCase() === lower);
}

export function isLiveChainId(chainId: number | null | undefined): chainId is LiveChainId {
  return chainId === sepolia.id || chainId === baseSepolia.id || chainId === unichainSepolia.id;
}

export function explorerAddress(explorer: string, address: string): string {
  return `${explorer.replace(/\/$/, '')}/address/${address}`;
}

export function explorerTx(explorer: string, hash: string): string {
  return `${explorer.replace(/\/$/, '')}/tx/${hash}`;
}

function laneFromFields(slug: OpenLaneSlug, fields: OpenDeploymentFields): OpenLane {
  const copy = LANE_COPY[slug];
  const retained = DEPLOYMENTS.lanes.find((lane) => lane.lane === slug);
  return {
    slug,
    chainId: copy.chainId,
    name: copy.name,
    short: copy.short,
    explorer: retained?.explorer ?? '',
    faucets: FAUCETS[slug],
    hook: parseAddress(fields.hook),
    publicRouter: parseAddress(fields.publicRouter),
    poolManager: parseAddress(fields.poolManager),
    poolId: parseBytes32(fields.poolId),
    token0: parseAddress(fields.token0),
    token1: parseAddress(fields.token1),
    epoch: fields.epoch,
    commitDeadline: fields.commitDeadline,
    revealDeadline: fields.revealDeadline,
    observationEndsAt: fields.observationEndsAt,
    deploymentSource: fields.deploymentSource,
    routerSource: fields.routerSource,
  };
}

export const OPEN_LANES: readonly OpenLane[] = (Object.keys(LANE_COPY) as OpenLaneSlug[]).map((slug) => laneFromFields(slug, openRosterDeployments[slug]));

export function openLaneBySlug(slug: string | null | undefined): OpenLane | undefined {
  return OPEN_LANES.find((lane) => lane.slug === slug);
}

export function openLaneByChain(chainId: number | null | undefined): OpenLane | undefined {
  return OPEN_LANES.find((lane) => lane.chainId === chainId);
}

export function v1HookFor(chainId: number): (typeof V1_FINALIZED_HOOKS)[number] | undefined {
  return V1_FINALIZED_HOOKS.find((lane) => lane.chainId === chainId);
}

/** Why a write to `hook` must not be sent. Null means the address may be attempted. */
export function writesDisabledReason(hook: Address | null): string | null {
  if (!hook) return 'Not deployed yet. This chain has no open-roster deployment json on disk, so commit, reveal, and swap stay off.';
  if (isFinalizedV1Hook(hook)) return 'This address is a finalized v1 hook. Commit and reveal are not sent to it.';
  return null;
}

export function routerWasPublished(lane: OpenLane): boolean {
  return Boolean(lane.publicRouter && lane.routerSource);
}

export { openHookAbi, openRosterMeta, publicRouterAbi };
