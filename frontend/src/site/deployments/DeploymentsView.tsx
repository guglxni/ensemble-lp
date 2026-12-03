import { DEPLOYMENTS, laneBySlug, recognisedReactive, testnetTotals } from '../../data/deployments';
import type { DeploymentsData } from '../../data/types';
import { STATUS } from '../../data/status';
import { DOCS } from '../config';
import { href } from '../router';
import { InlineMarkdown } from '../ui/InlineMarkdown';
import { Chip, ExternalLink } from '../ui/primitives';
import { LaneDetail } from './LaneDetail';
import { DeploymentsOverview } from './Overview';
import { ReactivePanel } from './ReactivePanel';

function Tabs({ data, current }: { data: DeploymentsData; current: string | null }) {
  const reactive = recognisedReactive(data);
  const items = [
    { id: null, label: 'Overview' },
    ...data.lanes.map((lane) => ({ id: lane.lane, label: lane.name })),
    { id: 'reactive', label: reactive ? 'Reactive Lasna' : 'Reactive Lasna (pending)' },
  ];
  return <nav className="view-tabs" aria-label="Deployment views">
    <ul>{items.map((item) => <li key={item.id ?? 'overview'}><a href={href.deployments(item.id ?? undefined)} aria-current={current === item.id ? 'page' : undefined}>{item.label}</a></li>)}</ul>
  </nav>;
}

export function DeploymentsView({ param, data = DEPLOYMENTS }: { param: string | null; data?: DeploymentsData }) {
  const totals = testnetTotals(data);
  const lane = laneBySlug(param, data);
  const unknown = param !== null && param !== 'reactive' && !lane;
  return <div className="view view-deployments">
    <header className="view-head">
      <p className="eyebrow">Testnet evidence · bundled at build time from <code>deployments/</code></p>
      <h1 tabIndex={-1} data-route-heading>On-chain deployments</h1>
      <p className="lead">The full core lifecycle, executed against each chain's canonical Uniswap v4 PoolManager: two curators commit and reveal, five direct positions are applied, two real swaps move the pool while the hook meters tick time, then the epoch is scored, finalized and unwound.</p>
      <div className="chip-row">
        <Chip tone={totals.verifiedLanes === totals.lanes ? 'signal' : 'notice'}>{totals.verifiedLanes}/{totals.lanes} lanes verified</Chip>
        <Chip tone="signal">{totals.finalized}/{totals.transactions} receipts finalized</Chip>
        <Chip tone="notice">Testnet only · mock tokens</Chip>
      </div>
    </header>
    <Tabs data={data} current={unknown ? null : param} />
    {unknown ? <div className="empty-state" role="note"><p>No retained lane is called <code>{param}</code>. Choose a lane above.</p></div> : null}
    {!unknown && lane ? <LaneDetail lane={lane} phases={data.phases} /> : null}
    {!unknown && param === 'reactive' ? <ReactivePanel data={data} /> : null}
    {!unknown && param === null ? <DeploymentsOverview data={data} /> : null}
    <aside className="boundary-note" aria-label="Testnet boundaries">
      <h2 className="h-block">Boundaries</h2>
      {STATUS.testnetBoundaries ? <p><InlineMarkdown source={`Honest boundaries: ${STATUS.testnetBoundaries}`} /></p> : null}
      <p>Re-check every receipt against the finalized head with <code>python3 -m tools.testnet_live.lane --lane &lt;lane&gt; --verify</code>. Generated page: <ExternalLink href={DOCS.testnet}>docs/TESTNET.md</ExternalLink>.</p>
    </aside>
  </div>;
}

export default DeploymentsView;
