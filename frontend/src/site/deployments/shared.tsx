import type { ReactNode } from 'react';
import type { DeploymentsData, LaneDeployment } from '../../data/types';
import { laneVerified, phaseTransactions } from '../../data/deployments';
import { formatInteger, formatUnixUtc, shortHex } from '../../lib/format';
import { href } from '../router';
import { Chip, ExplorerLink } from '../ui/primitives';
import { networkMark, TechnologyMark } from '../ui/TechnologyMark';

export function FinalityBadge({ lane }: { lane: LaneDeployment }) {
  const { finalizedCount, total, finalizedHead } = lane.verify;
  const verified = laneVerified(lane);
  return <Chip tone={verified ? 'signal' : 'notice'}>
    {verified ? `${finalizedCount}/${total} finalized` : `${finalizedCount}/${total} finalized · incomplete`}
    <span className="sr-only">{` at or below finalized head ${finalizedHead}`}</span>
  </Chip>;
}

export function PhaseBadge({ phase }: { phase: string }) {
  return <Chip tone={phase === 'FINALIZED' ? 'signal' : 'notice'} shape="square">{phase}</Chip>;
}

export function LaneCards({ data, level = 3 }: { data: DeploymentsData; level?: 3 | 4 }) {
  const H = level === 3 ? 'h3' : 'h4';
  return <ul className="lane-cards">
    {data.lanes.map((lane) => {
      const mark = networkMark(lane.chainId);
      return <li key={lane.lane} className="lane-card">
      <div className="lane-card-head">
        <H className="technology-label">{mark && <TechnologyMark technology={mark} />}{lane.name}</H>
        <span className="mono-value muted">chain {lane.chainId}</span>
      </div>
      <div className="chip-row"><PhaseBadge phase={lane.epoch.phase} /><FinalityBadge lane={lane} /></div>
      <dl className="kv">
        <div><dt>EnsembleHook</dt><dd><ExplorerLink explorer={lane.explorer} kind="address" value={lane.hook.address} label={`${lane.name} EnsembleHook`} /></dd></div>
        <div><dt>Hook flags</dt><dd><code>{lane.hook.low14Bits}</code> {lane.hook.afterSwapOnly ? 'AFTER_SWAP only' : 'unexpected flags'}</dd></div>
        <div><dt>Observation</dt><dd>{formatInteger(lane.epoch.observationSeconds)} s · {lane.epoch.swapCount} swaps</dd></div>
        <div><dt>Occupancy</dt><dd><code>[{lane.epoch.elapsedSeconds.join(', ')}]</code></dd></div>
        <div><dt>Blocks</dt><dd className="mono-value">{formatInteger(lane.totals.firstBlock)} → {formatInteger(lane.totals.lastBlock)}</dd></div>
      </dl>
      <a className="text-link" href={href.deployments(lane.lane)}>Inspect all {lane.totals.transactions} transactions<span aria-hidden="true"> →</span></a>
    </li>;
    })}
  </ul>;
}

/** Lifecycle phases down, lanes across: which retained transactions evidence each step on each chain. */
export function LifecycleMatrix({ data }: { data: DeploymentsData }) {
  return <div className="table-wrap" role="region" aria-label="Lifecycle evidence by chain" tabIndex={0}>
    <table className="matrix">
      <caption>Lifecycle phase evidence per chain. Each cell links to the first transaction of that phase.</caption>
      <thead><tr><th scope="col">Phase</th>{data.lanes.map((lane) => <th scope="col" key={lane.lane}>{lane.short}</th>)}</tr></thead>
      <tbody>
        {data.phases.map((phase) => <tr key={phase.id}>
          <th scope="row">{phase.label}</th>
          {data.lanes.map((lane) => {
            const txs = phaseTransactions(lane, phase.id);
            const first = txs[0];
            const ok = txs.length > 0 && txs.every((tx) => tx.status === 'SUCCESS' && tx.finalized);
            return <td key={lane.lane}>
              {first ? <a className={`matrix-cell ${ok ? 'is-ok' : 'is-warn'}`} href={`${lane.explorer}/tx/${first.hash}`} target="_blank" rel="noreferrer">
                <span className="matrix-mark" aria-hidden="true">{ok ? '■' : '◆'}</span>
                {txs.length} tx<span className="sr-only">{`, ${ok ? 'all succeeded and finalized' : 'not all finalized'}, ${lane.name} ${phase.label}, first transaction ${first.hash} (opens in a new tab)`}</span>
              </a> : <span className="matrix-cell is-none">none</span>}
            </td>;
          })}
        </tr>)}
      </tbody>
    </table>
  </div>;
}

export function ComparisonTable({ data }: { data: DeploymentsData }) {
  const rows: Array<[string, (lane: LaneDeployment) => ReactNode]> = [
    ['Chain ID', (lane) => <code>{lane.chainId}</code>],
    ['Canonical PoolManager', (lane) => <ExplorerLink explorer={lane.explorer} kind="address" value={lane.poolManager} label={`${lane.name} PoolManager`} />],
    ['EnsembleHook', (lane) => <ExplorerLink explorer={lane.explorer} kind="address" value={lane.hook.address} label={`${lane.name} EnsembleHook`} />],
    ['Hook salt attempts', (lane) => formatInteger(lane.hook.attempts)],
    ['Pool ID', (lane) => <code title={lane.poolId}>{shortHex(lane.poolId, 6, 4)}</code>],
    ['Transactions', (lane) => `${lane.verify.successCount}/${lane.verify.total} succeeded`],
    ['Finality', (lane) => <FinalityBadge lane={lane} />],
    ['Finalized head', (lane) => <span className="mono-value">{formatInteger(lane.verify.finalizedHead)}</span>],
    ['Total gas used', (lane) => <span className="mono-value">{formatInteger(lane.totals.gasUsed)}</span>],
    ['Observation window', (lane) => `${formatInteger(lane.epoch.observationSeconds)} s`],
    ['Observed swaps', (lane) => lane.epoch.swapCount],
    ['elapsedSeconds', (lane) => <code>[{lane.epoch.elapsedSeconds.join(', ')}]</code>],
    ['Final phase', (lane) => <PhaseBadge phase={lane.epoch.phase} />],
  ];
  return <div className="table-wrap" role="region" aria-label="Chain comparison" tabIndex={0}>
    <table className="compare">
      <caption>Three independent deployments; nothing is shared across chains.</caption>
      <thead><tr><th scope="col">Field</th>{data.lanes.map((lane) => <th scope="col" key={lane.lane}>{lane.name}</th>)}</tr></thead>
      <tbody>{rows.map(([label, cell]) => <tr key={label}><th scope="row">{label}</th>{data.lanes.map((lane) => <td key={lane.lane}>{cell(lane)}</td>)}</tr>)}</tbody>
    </table>
  </div>;
}

export function ObservationWindow({ lane }: { lane: LaneDeployment }) {
  return <span>{formatUnixUtc(lane.epoch.observationStartedAt)} → {formatUnixUtc(lane.epoch.observationEndsAt)}</span>;
}
