import { ResearchSignals } from '../research/ResearchSignals';
import { DEPLOYMENTS, laneBySlug, recognisedReactive, testnetTotals } from '../../data/deployments';
import type { DeploymentsData } from '../../data/types';
import { v1CallbackProofs } from '../../live/keepers.generated';
import { STATUS } from '../../data/status';
import { DOCS, repoFile } from '../config';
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
      <p className="lead">Finalized v1 evidence, not the live epoch. Each lane ran the full core lifecycle against that chain's canonical Uniswap v4 PoolManager with a fixed two-curator roster. Those hooks are closed. The open roster, on all three testnets, is the live epoch.</p>
      <div className="chip-row">
        <Chip tone={totals.verifiedLanes === totals.lanes ? 'signal' : 'notice'}>{totals.verifiedLanes}/{totals.lanes} lanes verified</Chip>
        <Chip tone="signal">{totals.finalized}/{totals.transactions} receipts finalized</Chip>
        <Chip tone="notice">Testnet only · mock tokens</Chip>
      </div>
    </header>
    <Tabs data={data} current={unknown ? null : param} />
    {unknown ? <div className="empty-state" role="note"><p>No retained lane is called <code>{param}</code>. Choose a lane above.</p></div> : null}
    {!unknown && lane ? <LaneDetail lane={lane} phases={data.phases} /> : null}
    {param === 'reactive' && data.reactive ? v1CallbackProofs.map(proof => {
      const sourceLane = data.lanes.find(item =>
        item.chainId === proof.chainId && item.hook.address.toLowerCase() === proof.hook.toLowerCase());
      if (!sourceLane) return null;
      return <article className="block" key={proof.finalizeTx}>
        <h2>{sourceLane.name} callback proof</h2>
        <p>Reactive callbacks closed and finalized v1 epoch {proof.epoch}. The public judge epoch uses a separate hook and schedule.</p>
        {!proof.attested && <p>Lasna result posting is unverified for these transactions.</p>}
        <div className="cta-row">
          <ExternalLink className="button-link" href={sourceLane.explorer + '/tx/' + proof.closeTx}>Close receipt ↗</ExternalLink>
          <ExternalLink className="button-link" href={sourceLane.explorer + '/tx/' + proof.finalizeTx}>Finalization receipt ↗</ExternalLink>
          <ExternalLink className="button-link" href={repoFile('deployments/reactive/' + proof.source)}>Evidence record ↗</ExternalLink>
        </div>
      </article>;
    }) : null}
    {!unknown && param === 'reactive' ? <ReactivePanel data={data} /> : null}
    {!unknown && param === null ? <><DeploymentsOverview data={data} /><ResearchSignals /></> : null}
    <aside className="boundary-note" aria-label="Testnet boundaries">
      <h2 className="h-block">Boundaries</h2>
      {STATUS.testnetBoundaries ? <p><InlineMarkdown source={`Honest boundaries: ${STATUS.testnetBoundaries}`} /></p> : null}
      <p>Re-check every receipt against the finalized head with <code>python3 -m tools.testnet_live.lane --lane &lt;lane&gt; --verify</code>. Generated page: <ExternalLink href={DOCS.testnet}>docs/TESTNET.md</ExternalLink>.</p>
    </aside>
  </div>;
}

export default DeploymentsView;
