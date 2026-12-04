import type { Address, Chain, Hex } from 'viem';
import { DEPLOYMENTS } from '../data/deployments';
import type { LaneDeployment, PublicDemo } from '../data/types';
import { LANE_CHAINS } from './chains';

export interface LiveLane {
  slug: string;
  name: string;
  short: string;
  chain: Chain;
  chainId: number;
  explorer: string;
  hook: Address;
  router: Address;
  poolManager: Address;
  poolId: Hex;
  token0: Address;
  token1: Address;
  /** The retained minimal unlock-callback helper; swaps from its own pre-minted mock balance. */
  swapHelper: Address;
  forecastValidation: Address;
  /** Retained deployer; the live owner is always re-read from the hook. */
  retainedOwner: Address;
  publicDemo: PublicDemo | null;
  retained: { epoch: number; firstBlock: number; lastBlock: number; applyTx: Hex | null; openTx: Hex | null };
  deployment: LaneDeployment;
}

function address(lane: LaneDeployment, name: string): Address {
  const found = lane.contracts.find((contract) => contract.name === name);
  if (!found) throw new Error(`${lane.lane}: missing ${name}`);
  return found.address as Address;
}

export function toLiveLane(lane: LaneDeployment): LiveLane {
  const chain = LANE_CHAINS[lane.lane];
  if (!chain) throw new Error(`No chain configured for ${lane.lane}`);
  const demo = lane.publicDemo;
  const sameDeployment = demo !== null && demo.hook.toLowerCase() === lane.hook.address.toLowerCase();
  return {
    slug: lane.lane,
    name: lane.name,
    short: lane.short,
    chain,
    chainId: lane.chainId,
    explorer: lane.explorer,
    hook: (demo?.hook ?? lane.hook.address) as Address,
    router: (demo?.router ?? address(lane, 'EnsembleRouter')) as Address,
    poolManager: lane.poolManager as Address,
    poolId: (demo?.poolId ?? lane.poolId) as Hex,
    token0: (demo?.token0 ?? address(lane, 'token0')) as Address,
    token1: (demo?.token1 ?? address(lane, 'token1')) as Address,
    swapHelper: address(lane, 'SwapHelper'),
    forecastValidation: address(lane, 'ForecastValidation'),
    retainedOwner: (lane.roles.find((role) => role.role === 'deployer')?.address ?? '0x0000000000000000000000000000000000000000') as Address,
    publicDemo: demo,
    retained: {
      epoch: lane.epoch.epoch,
      firstBlock: lane.totals.firstBlock,
      lastBlock: lane.totals.lastBlock,
      applyTx: sameDeployment || demo === null ? ((lane.transactions.find((tx) => tx.stage === 'apply')?.hash ?? null) as Hex | null) : null,
      openTx: (lane.transactions.find((tx) => tx.stage === 'open-epoch')?.hash ?? null) as Hex | null,
    },
    deployment: lane,
  };
}

export const LIVE_LANES: LiveLane[] = DEPLOYMENTS.lanes.map(toLiveLane);
export const DEFAULT_LANE = LIVE_LANES.find((lane) => lane.slug === 'base-sepolia') ?? LIVE_LANES[0]!;

export function liveLane(slug: string | null | undefined): LiveLane | undefined {
  return LIVE_LANES.find((lane) => lane.slug === slug);
}

export function laneForChain(chainId: number | undefined): LiveLane | undefined {
  return LIVE_LANES.find((lane) => lane.chainId === chainId);
}
