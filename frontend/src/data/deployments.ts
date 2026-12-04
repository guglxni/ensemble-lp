import raw from './deployments.json';
import type { DeploymentsData, LaneDeployment, ReactiveEvidence } from './types';

export const DEPLOYMENTS = raw as unknown as DeploymentsData;

export function laneBySlug(slug: string | null, data: DeploymentsData = DEPLOYMENTS): LaneDeployment | undefined {
  return data.lanes.find((lane) => lane.lane === slug);
}

/** A lane counts as verified only when every retained receipt succeeded at or below the finalized head and the epoch finalized. */
export function laneVerified(lane: LaneDeployment): boolean {
  return lane.verify.allFinalized && lane.verify.finalizedCount === lane.verify.total && lane.verify.successCount === lane.verify.total && lane.epoch.phase === 'FINALIZED' && lane.verify.phase === 'FINALIZED';
}

export function testnetTotals(data: DeploymentsData = DEPLOYMENTS) {
  const lanes = data.lanes;
  return {
    lanes: lanes.length,
    verifiedLanes: lanes.filter(laneVerified).length,
    transactions: lanes.reduce((sum, lane) => sum + lane.verify.total, 0),
    finalized: lanes.reduce((sum, lane) => sum + lane.verify.finalizedCount, 0),
    swaps: lanes.reduce((sum, lane) => sum + lane.epoch.swapCount, 0),
  };
}

export function recognisedReactive(data: DeploymentsData = DEPLOYMENTS): ReactiveEvidence | null {
  return data.reactive && data.reactive.recognised ? data.reactive : null;
}

export function phaseTransactions(lane: LaneDeployment, phase: string) {
  return lane.transactions.filter((tx) => tx.phase === phase);
}

/** Measured occupancy share y_k = elapsedSeconds_k / T as an exact fraction string pair. */
export function occupancy(lane: LaneDeployment): Array<{ seconds: number; share: number }> {
  const total = lane.epoch.observationSeconds;
  return lane.epoch.elapsedSeconds.map((seconds) => ({ seconds, share: total > 0 ? seconds / total : 0 }));
}
