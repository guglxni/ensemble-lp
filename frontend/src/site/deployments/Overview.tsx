import type { DeploymentsData } from '../../data/types';
import { ReactiveSummaryCard } from './ReactiveSummary';
import { ComparisonTable, LaneCards, LifecycleMatrix } from './shared';

export function DeploymentsOverview({ data, level = 2 }: { data: DeploymentsData; level?: 2 | 3 }) {
  const H = level === 2 ? 'h2' : 'h3';
  const sub: 3 | 4 = level === 2 ? 3 : 4;
  return <>
    <H className="sr-only">Lanes</H>
    <LaneCards data={data} level={sub} />
    <section className="block" aria-labelledby="matrix-title">
      <H id="matrix-title" className="h-block">Lifecycle, chain by chain</H>
      <p className="muted">Every protocol phase ran on every lane. Squares mean every transaction in that phase succeeded and sits at or below the chain's finalized head.</p>
      <LifecycleMatrix data={data} />
    </section>
    <section className="block" aria-labelledby="compare-title">
      <H id="compare-title" className="h-block">Side-by-side</H>
      <ComparisonTable data={data} />
    </section>
    <section className="block" aria-labelledby="reactive-summary-title">
      <H id="reactive-summary-title" className="h-block">Automation</H>
      <ReactiveSummaryCard data={data} level={sub} />
    </section>
  </>;
}
