import { isFinalizedV1Hook, parseAddress, type OpenLane } from './addresses';
import { keeperRecords, type KeeperRecord } from './keepers.generated';

export function keeperForChain(chainId: number): KeeperRecord | undefined {
  return keeperRecords.find((record) => record.chainId === chainId);
}

/** Status copied from the recorded summary. A missing file is not described as a running keeper. */
export function keeperSummary(record: KeeperRecord | undefined, lane: OpenLane): string {
  if (!record) return 'No keeper record on disk for this chain.';
  const paused = record.paused ? ' The recorded run paused the reactive contract.' : '';
  const sameHook = lane.hook && record.hook.toLowerCase() === lane.hook.toLowerCase();
  if (sameHook) return `The recorded keeper watches this open-roster hook.${paused}`;
  if (isFinalizedV1Hook(record.hook)) return `The recorded keeper watches the finalized v1 hook on this chain, not the open-roster hook.${paused}`;
  return `A keeper record is on disk for hook ${record.hook}.${paused}`;
}

export function keeperAddresses(record: KeeperRecord | undefined): { adapter: ReturnType<typeof parseAddress>; rc: ReturnType<typeof parseAddress> } {
  return { adapter: parseAddress(record?.adapter), rc: parseAddress(record?.rc) };
}
