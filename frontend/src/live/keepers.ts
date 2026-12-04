import { parseAddress, type OpenLane } from './addresses';
import { judgeKeepers, v1CallbackProofs, type JudgeKeeperRecord, type V1CallbackProof } from './keepers.generated';

export function judgeKeeperForChain(chainId: number): JudgeKeeperRecord | undefined {
  return judgeKeepers.find((record) => record.chainId === chainId);
}

/** The judge keeper is paused. That pause did not close or finalize epoch 2. */
export function keeperSummary(record: JudgeKeeperRecord | undefined, lane: OpenLane): string {
  if (!record) return 'No keeper record on disk for this chain.';
  const sameHook = lane.hook && record.hook.toLowerCase() === lane.hook.toLowerCase();
  const watching = sameHook ? 'It watches this open-roster hook.' : `It watches hook ${record.hook}.`;
  if (record.paused) return `Paused. ${watching} The pause did not close or finalize the judge epoch.`;
  return watching;
}

export function keeperAddresses(record: JudgeKeeperRecord | undefined): { adapter: ReturnType<typeof parseAddress>; rc: ReturnType<typeof parseAddress> } {
  return { adapter: parseAddress(record?.adapter), rc: parseAddress(record?.rc) };
}

export function v1ProofForHook(hook: string): V1CallbackProof | undefined {
  return v1CallbackProofs.find((proof) => proof.hook.toLowerCase() === hook.toLowerCase());
}

export function v1ProofSummary(proof: V1CallbackProof): string {
  const done = `Callback-closed and callback-finalized epoch ${proof.epoch} of this v1 hook.`;
  if (proof.attested) return done;
  return `${done} Lasna getCallbacks had not posted those results, so this proof is not fully attested.`;
}
