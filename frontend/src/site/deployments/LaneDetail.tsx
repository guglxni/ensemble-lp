import { useState } from 'react';
import type { DeploymentsData, LaneDeployment, LaneTransaction } from '../../data/types';
import { phaseTransactions } from '../../data/deployments';
import { formatInteger, formatUnixUtc, plural } from '../../lib/format';
import { OccupancyInstrument } from '../ui/charts';
import { revealAndFocus } from '../ui/scroll';
import { Chip, CopyButton, ExplorerLink, HashValue } from '../ui/primitives';
import { v1ProofForHook, v1ProofSummary } from '../../live/keepers';
import { FinalityBadge, PhaseBadge } from './shared';

// Uniswap v4 Hooks permission bits, most significant first (v4-core Hooks.sol, bits 13..0).
export const HOOK_FLAGS = [
  'BEFORE_INITIALIZE', 'AFTER_INITIALIZE', 'BEFORE_ADD_LIQUIDITY', 'AFTER_ADD_LIQUIDITY', 'BEFORE_REMOVE_LIQUIDITY',
  'AFTER_REMOVE_LIQUIDITY', 'BEFORE_SWAP', 'AFTER_SWAP', 'BEFORE_DONATE', 'AFTER_DONATE', 'BEFORE_SWAP_RETURNS_DELTA',
  'AFTER_SWAP_RETURNS_DELTA', 'AFTER_ADD_LIQUIDITY_RETURNS_DELTA', 'AFTER_REMOVE_LIQUIDITY_RETURNS_DELTA',
] as const;

export function decodeHookFlags(address: string): Array<{ name: string; bit: number; set: boolean }> {
  const low = BigInt(address) & 0x3fffn;
  return HOOK_FLAGS.map((name, index) => {
    const bit = 13 - index;
    return { name, bit, set: (low >> BigInt(bit)) % 2n === 1n };
  });
}

function HookFlagStrip({ address }: { address: string }) {
  const flags = decodeHookFlags(address);
  const set = flags.filter((flag) => flag.set).map((flag) => flag.name);
  return <div className="flag-strip">
    <ol aria-label="Hook permission bits 13 to 0">
      {flags.map((flag) => <li key={flag.name} className={flag.set ? 'is-set' : undefined} title={`bit ${flag.bit}: ${flag.name}`}>
        <span className="sr-only">{`bit ${flag.bit} ${flag.name} ${flag.set ? 'set' : 'clear'}`}</span>
      </li>)}
    </ol>
    <p>Low 14 address bits enable <strong>{set.length ? set.join(', ') : 'no callbacks'}</strong> and nothing else; no return delta.</p>
  </div>;
}

function TransactionRow({ lane, tx }: { lane: LaneDeployment; tx: LaneTransaction }) {
  const [open, setOpen] = useState(false);
  const id = `tx-${lane.lane}-${tx.index}`;
  return <li className={`tx-row${open ? ' is-open' : ''}`}>
    <div className="tx-line">
      <button type="button" className="tx-toggle" aria-expanded={open} aria-controls={id} onClick={() => setOpen((value) => !value)}>
        <span className="tx-index">{String(tx.index).padStart(2, '0')}</span>
        <span className="tx-label">{tx.label}</span>
        <span className="sr-only">, details</span>
      </button>
      <ExplorerLink explorer={lane.explorer} kind="tx" value={tx.hash} label={tx.label} />
      <span className="tx-meta mono-value">block {formatInteger(tx.block)}</span>
      <span className={`tx-state ${tx.status === 'SUCCESS' && tx.finalized ? 'is-ok' : 'is-warn'}`}>{tx.status === 'SUCCESS' ? 'Success' : tx.status}{tx.finalized ? ' · finalized' : ' · not finalized'}</span>
    </div>
    <div id={id} className="tx-detail" hidden={!open}>
      <dl className="kv">
        <div><dt>Hash</dt><dd><code className="mono-value break">{tx.hash}</code> <CopyButton value={tx.hash} label={`${tx.label} transaction hash`} /></dd></div>
        <div><dt>Stage</dt><dd><code>{tx.stage}</code></dd></div>
        <div><dt>Block</dt><dd className="mono-value">{formatInteger(tx.block)}</dd></div>
        <div><dt>Gas used</dt><dd className="mono-value">{formatInteger(tx.gasUsed)}</dd></div>
        <div><dt>Receipt</dt><dd>{tx.status}{tx.finalized ? `, at or below finalized head ${formatInteger(lane.verify.finalizedHead)}` : ', above the finalized head when verified'}</dd></div>
      </dl>
      <a className="text-link" href={`${lane.explorer}/tx/${tx.hash}`} target="_blank" rel="noreferrer">Open on explorer<span className="sr-only"> (opens in a new tab)</span><span aria-hidden="true"> ↗</span></a>
    </div>
  </li>;
}

function TransactionTimeline({ lane, phases }: { lane: LaneDeployment; phases: DeploymentsData['phases'] }) {
  const groups = phases.map((phase) => ({ ...phase, txs: phaseTransactions(lane, phase.id) })).filter((group) => group.txs.length > 0);
  const jump = (id: string) => {
    revealAndFocus(document.getElementById(`phase-${lane.lane}-${id}`));
  };
  return <section className="timeline" aria-labelledby={`timeline-${lane.lane}`}>
    <h3 id={`timeline-${lane.lane}`}>All {lane.totals.transactions} transactions, in order</h3>
    <nav className="stage-strip" aria-label={`Jump to a lifecycle phase on ${lane.name}`}>
      {groups.map((group) => <button key={group.id} type="button" onClick={() => jump(group.id)}>{group.label}<span className="count">{group.txs.length}</span></button>)}
    </nav>
    {groups.map((group) => <section key={group.id} className="timeline-group" aria-labelledby={`phase-${lane.lane}-${group.id}`}>
      <h4 id={`phase-${lane.lane}-${group.id}`} tabIndex={-1}>{group.label} <span className="muted">· {plural(group.txs.length, 'transaction')}</span></h4>
      <ol className="tx-list">{group.txs.map((tx) => <TransactionRow key={tx.hash} lane={lane} tx={tx} />)}</ol>
    </section>)}
  </section>;
}

export function LaneDetail({ lane, phases }: { lane: LaneDeployment; phases: DeploymentsData['phases'] }) {
  const { epoch } = lane;
  const v1Proof = v1ProofForHook(lane.hook.address);
  return <article className="lane-detail" aria-labelledby={`lane-${lane.lane}`}>
    <header className="lane-detail-head">
      <div>
        <p className="eyebrow">Chain {lane.chainId} · independent deployment · mode {lane.mode}</p>
        <h2 id={`lane-${lane.lane}`} tabIndex={-1}>{lane.name}</h2>
      </div>
      <div className="chip-row"><PhaseBadge phase={epoch.phase} /><FinalityBadge lane={lane} /><Chip tone="neutral">{epoch.swapCount} observed swaps</Chip><Chip tone="notice">Finalized v1 evidence</Chip></div>
    </header>
    <p className="fine">This hook is a finalized v1 deployment with a fixed roster. The live epoch does not send commit or reveal here.</p>
    {v1Proof ? <p className="fine">{v1ProofSummary(v1Proof)} This is a separate v1 proof, not the open-roster judge epoch. Close <ExplorerLink explorer={lane.explorer} kind="tx" value={v1Proof.closeTx} label="callback close" /> Finalize <ExplorerLink explorer={lane.explorer} kind="tx" value={v1Proof.finalizeTx} label="callback finalize" /></p> : null}

    <div className="detail-grid">
      <section className="panel-lite" aria-labelledby={`identity-${lane.lane}`}>
        <h3 id={`identity-${lane.lane}`}>Pool and hook identity</h3>
        <dl className="kv">
          <div><dt>Pool ID</dt><dd><HashValue value={lane.poolId} label={`${lane.name} pool ID`} /></dd></div>
          <div><dt>PoolManager</dt><dd><ExplorerLink explorer={lane.explorer} kind="address" value={lane.poolManager} label={`${lane.name} canonical PoolManager`} /> <span className="muted">canonical v4</span></dd></div>
          <div><dt>EnsembleHook</dt><dd><ExplorerLink explorer={lane.explorer} kind="address" value={lane.hook.address} full label={`${lane.name} EnsembleHook`} /></dd></div>
          <div><dt>Hook flags</dt><dd><code>{lane.hook.low14Bits}</code> {lane.hook.afterSwapOnly ? '= AFTER_SWAP only (0x40)' : 'unexpected permission bits'}</dd></div>
          <div><dt>CREATE2 salt</dt><dd><HashValue value={lane.hook.salt} label="hook salt" /> mined in {formatInteger(lane.hook.attempts)} attempts</dd></div>
        </dl>
        <HookFlagStrip address={lane.hook.address} />
      </section>

      <section className="panel-lite" aria-labelledby={`epoch-${lane.lane}`}>
        <h3 id={`epoch-${lane.lane}`}>Epoch {epoch.epoch} outcome</h3>
        <dl className="kv">
          <div><dt>Final phase</dt><dd>{epoch.phase} · finalize reason <code>{epoch.finalizeReasonName ?? epoch.finalizeReason}</code></dd></div>
          <div><dt>Opened</dt><dd>{formatUnixUtc(epoch.openedAt)}</dd></div>
          <div><dt>Commit / reveal deadlines</dt><dd>{formatUnixUtc(epoch.commitDeadline)} / {formatUnixUtc(epoch.revealDeadline)}</dd></div>
          <div><dt>Observation window</dt><dd>{formatUnixUtc(epoch.observationStartedAt)} → {formatUnixUtc(epoch.observationEndsAt)} · T = {formatInteger(epoch.observationSeconds)} s</dd></div>
          <div><dt>elapsedSeconds</dt><dd><code>[{epoch.elapsedSeconds.join(', ')}]</code></dd></div>
          <div><dt>Starting / last tick</dt><dd><code>{epoch.startingTick}</code> / <code>{epoch.lastTick}</code></dd></div>
          <div><dt>Active position set</dt><dd><HashValue value={lane.allocation.activeSetHash} label="active position-set hash" /></dd></div>
          <div><dt>Allocation evidence</dt><dd><HashValue value={lane.allocation.evidenceHash} label="allocation evidence hash" /></dd></div>
          <div><dt>Config / grid / roster</dt><dd className="stack"><HashValue value={epoch.configHash} label="config hash" /><HashValue value={epoch.gridHash} label="grid hash" /><HashValue value={epoch.rosterHash} label="roster hash" /></dd></div>
        </dl>
      </section>
    </div>

    <section className="panel-lite" aria-label={`Revealed forecasts and measured occupancy on ${lane.name}`}>
      <OccupancyInstrument lanes={[lane]} />
    </section>

    <section aria-labelledby={`contracts-${lane.lane}`}>
      <h3 id={`contracts-${lane.lane}`}>Contracts</h3>
      <div className="table-wrap" role="region" aria-label={`${lane.name} contracts`} tabIndex={0}>
        <table>
          <thead><tr><th scope="col">Contract</th><th scope="col">Role</th><th scope="col">Address</th></tr></thead>
          <tbody>
            {lane.contracts.map((contract) => <tr key={contract.name}>
              <th scope="row"><code>{contract.name}</code></th>
              <td>{contract.kind === 'mock-token' ? <Chip tone="notice">Testnet mock</Chip> : null} {contract.role}</td>
              <td><ExplorerLink explorer={lane.explorer} kind="address" value={contract.address} full label={contract.name} /></td>
            </tr>)}
            {lane.roles.map((role) => <tr key={role.role}>
              <th scope="row"><code>{role.role}</code></th>
              <td>Externally owned account</td>
              <td><ExplorerLink explorer={lane.explorer} kind="address" value={role.address} full label={role.role} /></td>
            </tr>)}
          </tbody>
        </table>
      </div>
    </section>

    <TransactionTimeline lane={lane} phases={phases} />

    <p className="fine">Totals: {formatInteger(lane.totals.gasUsed)} gas across blocks {formatInteger(lane.totals.firstBlock)} to {formatInteger(lane.totals.lastBlock)}. Sources: {lane.sources.map((source) => <span key={source.path}><code>{source.path}</code> <span className="muted">sha256 {source.sha256.slice(0, 12)}…</span>{' '}</span>)}</p>
  </article>;
}
