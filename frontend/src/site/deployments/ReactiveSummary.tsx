import type { DeploymentsData, ReactiveEvidence } from '../../data/types';
import { REPO_URL } from '../config';
import { href } from '../router';
import { Chip, ExternalLink } from '../ui/primitives';

export const REACTIVE_PR_URL = `${REPO_URL}/pull/8`;

export type Verdict = { tone: 'signal' | 'notice' | 'danger'; title: string; body: string };

export function reactiveVerdict(evidence: ReactiveEvidence): Verdict {
  if (evidence.callbacks.proven) {
    return { tone: 'signal', title: 'Callback proven', body: `${evidence.callbacks.applied} Reactive callback(s) were delivered and applied on ${evidence.lane}, per the retained destination events.` };
  }
  const fallback = evidence.manualFallback.length ? ` The epoch was finished by a labelled manual fallback (${evidence.manualFallback.join(', ')}), which is not Reactive evidence.` : '';
  return {
    tone: 'danger',
    title: 'Callback NOT proven',
    body: `The RC recorded ${evidence.callbacks.requested} callback requests and the adapter recorded ${evidence.callbacks.destinationEvents.length} destination events.${fallback}`,
  };
}

export function ReactiveAbsent({ compact = false, level = 3 }: { compact?: boolean; level?: 2 | 3 | 4 }) {
  const H = level === 2 ? 'h2' : level === 3 ? 'h3' : 'h4';
  return <div className={`reactive-card is-absent${compact ? ' is-compact' : ''}`}>
    <div className="reactive-head"><H>Reactive Lasna keeper</H><Chip tone="neutral">Not in this build</Chip></div>
    <p>No <code>deployments/reactive/summary.json</code> is retained on this branch, so nothing is claimed here. The keeper exercise is tracked in <ExternalLink href={REACTIVE_PR_URL}>pull request #8</ExternalLink>; this panel renders from its evidence automatically once that file lands.</p>
  </div>;
}

export function ReactiveSummaryCard({ data, level = 3 }: { data: DeploymentsData; level?: 3 | 4 }) {
  const H = level === 3 ? 'h3' : 'h4';
  const evidence = data.reactive;
  if (!evidence) return <ReactiveAbsent compact level={level} />;
  if (!evidence.recognised) return <div className="reactive-card is-absent is-compact"><div className="reactive-head"><H>Reactive Lasna keeper</H><Chip tone="notice">Unrecognised evidence</Chip></div><p>Evidence with schema <code>{evidence.schema}</code> is present but this build does not interpret it; read the file directly.</p></div>;
  const verdict = reactiveVerdict(evidence);
  return <div className="reactive-card is-compact">
    <div className="reactive-head"><H>Archived Reactive Lasna trial</H><Chip tone={verdict.tone}>{verdict.title}</Chip></div>
    <p>RC on Reactive Lasna (<code>{evidence.lasnaChainId}</code>) with a destination adapter on {evidence.lane} (<code>{evidence.laneChainId}</code>), epoch {evidence.epoch.epoch}. {verdict.body}</p>
    <a className="text-link" href={href.deployments('reactive')}>Inspect the keeper evidence<span aria-hidden="true"> →</span></a>
  </div>;
}
