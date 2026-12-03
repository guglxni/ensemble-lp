import type { Address } from 'viem';
import type { PhaseName } from './protocol';
import { writesDisabledReason } from './addresses';

export type ActionId = 'connect' | 'switch' | 'beginReveal' | 'lockCohort' | 'commit' | 'reveal' | 'close';

export interface ActionContext {
  connected: boolean;
  walletChainId: number | null;
  laneChainId: number;
  laneName: string;
  hook: Address | null;
  phase: PhaseName | null;
  loaded: boolean;
  now: number;
  commitDeadline: number;
  revealDeadline: number;
  observationEndsAt: number;
  hasBeginReveal: boolean;
  hasLockCohort: boolean;
  hasRequestClose: boolean;
  accountCommitted: boolean;
  accountRevealed: boolean;
  binsValid: boolean;
  canBindCommitment: boolean;
  hasStoredReveal: boolean;
}

export interface PrimaryAction {
  id: ActionId;
  label: string;
  pendingLabel: string;
  enabled: boolean;
  reason: string | null;
}

function hold(id: ActionId, label: string, reason: string): PrimaryAction {
  return { id, label, pendingLabel: label, enabled: false, reason };
}

/** The single next step for the connected wallet. Swap is a separate control on the swap strip. */
export function primaryAction(input: ActionContext): PrimaryAction {
  if (!input.connected) {
    return { id: 'connect', label: 'Connect wallet', pendingLabel: 'Connecting…', enabled: true, reason: null };
  }
  if (input.walletChainId !== input.laneChainId) {
    return { id: 'switch', label: `Switch to ${input.laneName}`, pendingLabel: 'Switching…', enabled: true, reason: null };
  }
  const refused = writesDisabledReason(input.hook);
  if (refused) return hold('commit', 'Commit forecast', refused);
  if (!input.loaded || !input.phase) return hold('commit', 'Commit forecast', 'Reading the epoch from the chain.');

  if (input.phase === 'COMMIT' && input.now >= input.commitDeadline && input.hasBeginReveal) {
    return { id: 'beginReveal', label: 'Open the reveal window', pendingLabel: 'Opening reveal…', enabled: true, reason: null };
  }
  if (input.phase === 'COMMIT') {
    if (input.accountCommitted) return hold('commit', 'Commit forecast', 'This wallet already committed. Reveal opens after the commit deadline.');
    if (!input.binsValid) return hold('commit', 'Commit forecast', 'The five bins must each be at least 0.000001 and sum to 1.');
    if (!input.canBindCommitment) return hold('commit', 'Commit forecast', 'The epoch read is missing the pool, grid, or roster hash, so the commitment cannot be bound.');
    return { id: 'commit', label: 'Commit forecast', pendingLabel: 'Committing…', enabled: true, reason: null };
  }
  if (input.phase === 'REVEAL' && input.now >= input.revealDeadline && input.hasLockCohort) {
    return { id: 'lockCohort', label: 'Lock the cohort', pendingLabel: 'Locking cohort…', enabled: true, reason: null };
  }
  if (input.phase === 'REVEAL') {
    if (!input.accountCommitted) return hold('reveal', 'Reveal forecast', 'This wallet did not commit, so there is nothing to reveal.');
    if (input.accountRevealed) return hold('reveal', 'Reveal forecast', 'This wallet already revealed.');
    if (!input.hasStoredReveal) return hold('reveal', 'Reveal forecast', 'Paste the salt saved when you committed. This browser does not have it.');
    if (!input.binsValid) return hold('reveal', 'Reveal forecast', 'The five bins must each be at least 0.000001 and sum to 1.');
    return { id: 'reveal', label: 'Reveal forecast', pendingLabel: 'Revealing…', enabled: true, reason: null };
  }
  if ((input.phase === 'ACTIVE' && input.observationEndsAt > 0 && input.now >= input.observationEndsAt) || input.phase === 'CLOSING') {
    if (input.hasRequestClose) {
      return { id: 'close', label: 'Close the observation', pendingLabel: 'Closing…', enabled: true, reason: null };
    }
    return hold('close', 'Close the observation', 'The observation window has ended.');
  }
  if (input.phase === 'ACTIVE') return hold('commit', 'Commit forecast', 'Commit and reveal are closed. Swap while the hook meters the pool.');
  if (input.phase === 'FINALIZED') return hold('commit', 'Commit forecast', 'This epoch is finalized.');
  return hold('commit', 'Commit forecast', 'No epoch is open for forecasts.');
}
