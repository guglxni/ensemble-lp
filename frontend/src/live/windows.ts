import type { PhaseName } from './protocol';

export const PHASE_LABEL: Record<PhaseName, string> = {
  IDLE: 'Not open',
  COMMIT: 'Commit',
  REVEAL: 'Reveal',
  ACTIVE: 'Observing',
  CLOSING: 'Closing',
  FINALIZED: 'Finalized',
};

export const PHASE_DETAIL: Record<PhaseName, string> = {
  IDLE: 'No epoch is accepting forecasts.',
  COMMIT: 'Submit the hash of a five-bin forecast. The bins stay off the chain until you reveal them.',
  REVEAL: 'Publish the five bins and the salt that reproduce your commitment.',
  ACTIVE: 'The hook is metering how long the tick spends in each bin. A swap through the public router moves the pool.',
  CLOSING: 'The observation window has ended. Scoring finishes when the epoch is closed.',
  FINALIZED: 'This epoch is closed. The cohort, the scores, and the measured occupancy are final.',
};

export type WindowKey = 'commit' | 'reveal' | 'observe' | 'close';

export interface EpochClock {
  openedAt: number;
  commitDeadline: number;
  revealDeadline: number;
  observationStartedAt: number;
  observationEndsAt: number;
  fixedCloseCap: number;
}

export interface WindowSpan {
  key: WindowKey;
  label: string;
  start: number;
  end: number;
}

export function epochWindows(clock: EpochClock): WindowSpan[] {
  const observeStart = clock.observationStartedAt > 0 ? clock.observationStartedAt : clock.revealDeadline;
  const observeEnd = clock.observationEndsAt > 0 ? clock.observationEndsAt : clock.fixedCloseCap;
  return [
    { key: 'commit', label: 'Commit', start: clock.openedAt, end: clock.commitDeadline },
    { key: 'reveal', label: 'Reveal', start: clock.commitDeadline, end: clock.revealDeadline },
    { key: 'observe', label: 'Observe', start: observeStart, end: observeEnd },
    { key: 'close', label: 'Close', start: observeEnd, end: clock.fixedCloseCap > observeEnd ? clock.fixedCloseCap : observeEnd },
  ];
}

export function activeWindow(phase: PhaseName): WindowKey | null {
  if (phase === 'COMMIT') return 'commit';
  if (phase === 'REVEAL') return 'reveal';
  if (phase === 'ACTIVE') return 'observe';
  if (phase === 'CLOSING') return 'close';
  return null;
}

/** Whole seconds remaining until `deadline`. Chain time is the clock; a past deadline is zero. */
export function remainingSeconds(deadline: number, now: number): number {
  if (!Number.isFinite(deadline) || !Number.isFinite(now)) return 0;
  return Math.max(0, Math.floor(deadline - now));
}

/** Chain time at `nowMs`, advanced from the block timestamp captured with the read. */
export function chainNow(blockTimestamp: number, fetchedAtMs: number, nowMs: number): number {
  const elapsed = Math.max(0, (nowMs - fetchedAtMs) / 1000);
  return blockTimestamp + elapsed;
}

export function windowProgress(span: WindowSpan, now: number): number {
  const length = span.end - span.start;
  if (length <= 0) return now >= span.end ? 1 : 0;
  return Math.min(1, Math.max(0, (now - span.start) / length));
}

export function formatDuration(totalSeconds: number): string {
  const seconds = Math.max(0, Math.floor(totalSeconds));
  const days = Math.floor(seconds / 86_400);
  const hours = Math.floor((seconds % 86_400) / 3_600);
  const minutes = Math.floor((seconds % 3_600) / 60);
  const remainder = seconds % 60;
  if (days > 0) return `${days}d ${hours}h`;
  if (hours > 0) return `${hours}h ${minutes}m`;
  if (minutes > 0) return `${minutes}m ${remainder.toString().padStart(2, '0')}s`;
  return `${remainder}s`;
}
