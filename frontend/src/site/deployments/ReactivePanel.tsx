import type { DeploymentsData, ReactiveEvidence } from '../../data/types';
import { formatInteger } from '../../lib/format';
import { repoFile } from '../config';
import { Chip, ExplorerLink, ExternalLink } from '../ui/primitives';
import { ReactiveAbsent, reactiveVerdict, type Verdict } from './ReactiveSummary';

export { REACTIVE_PR_URL, ReactiveAbsent, ReactiveSummaryCard, reactiveVerdict } from './ReactiveSummary';

function armedState(evidence: ReactiveEvidence): Verdict {
  const armed = evidence.armed.rcSubscribed === 'true';
  const boundBothWays = evidence.armed.rcCallback !== null && evidence.adapter !== null && evidence.armed.rcCallback.toLowerCase() === evidence.adapter.address.toLowerCase()
    && evidence.rc !== null && evidence.armed.adapterCallbackSender?.toLowerCase() === evidence.rc.address.toLowerCase();
  if (armed && boundBothWays) {
    return { tone: 'signal', title: 'Subscribed and cross-bound while armed', body: 'RC readback subscribed = true; RC callback = adapter and adapter callback sender = RC.' };
  }
  return { tone: 'notice', title: 'Subscription not confirmed', body: 'The retained readback does not show both a live subscription and a matching RC/adapter binding.' };
}

export function ReactivePanel({ data }: { data: DeploymentsData }) {
  const evidence = data.reactive;
  if (!evidence) return <ReactiveAbsent level={2} />;
  if (!evidence.recognised) {
    return <div className="reactive-card is-absent"><div className="reactive-head"><h2 className="h-block">Reactive Lasna keeper</h2><Chip tone="notice">Unrecognised evidence</Chip></div>
      <p>Evidence with schema <code>{evidence.schema}</code> is present but this build does not interpret it. Files: {evidence.sources.map((source) => <code key={source.path}>{source.path} </code>)}</p></div>;
  }
  const verdict = reactiveVerdict(evidence);
  const armed = armedState(evidence);
  const { lane: laneExplorer, lasna } = evidence.explorers;
  return <article className="reactive-card" aria-labelledby="reactive-title">
    <div className="reactive-head">
      <h2 id="reactive-title" className="h-block">Archived keeper trial · epoch {evidence.epoch.epoch} on {evidence.lane}</h2>
      <div className="chip-row">
        <Chip tone={evidence.rc && evidence.adapter ? 'signal' : 'notice'}>{evidence.rc && evidence.adapter ? 'Deployed' : 'Not fully deployed'}</Chip>
        <Chip tone={armed.tone}>{armed.title}</Chip>
        <Chip tone={verdict.tone} shape={verdict.tone === 'signal' ? 'dot' : 'square'}>{verdict.title}</Chip>
      </div>
    </div>
    <div className={`verdict verdict-${verdict.tone}`} role="note"><strong>{verdict.title}.</strong> {verdict.body}</div>
    <dl className="kv kv-wide">
      {evidence.rc ? <div><dt>RC (Lasna {evidence.lasnaChainId})</dt><dd><ExplorerLink explorer={lasna} kind="address" value={evidence.rc.address} label="Reactive contract" /> · block {formatInteger(evidence.rc.block)}</dd></div> : null}
      {evidence.adapter ? <div><dt>Adapter ({evidence.lane})</dt><dd><ExplorerLink explorer={laneExplorer} kind="address" value={evidence.adapter.address} label="Destination adapter" /> · block {formatInteger(evidence.adapter.block)}</dd></div> : null}
      <div><dt>Target hook</dt><dd><ExplorerLink explorer={laneExplorer} kind="address" value={evidence.hook} label="Target EnsembleHook" /></dd></div>
      {evidence.network ? <div><dt>Callback proxy</dt><dd><ExplorerLink explorer={laneExplorer} kind="address" value={evidence.network.callbackProxy} label="Callback proxy" /></dd></div> : null}
      {evidence.parameters ? <div><dt>Callback</dt><dd><code>{evidence.parameters.callbackSignature}</code> · gas limit {formatInteger(evidence.parameters.callbackGasLimit)} · cap {evidence.parameters.maxRequests}</dd></div> : null}
      <div><dt>Armed readback</dt><dd>{armed.body}</dd></div>
      <div><dt>At the end</dt><dd>subscribed = <code>{evidence.final.subscribed ?? 'unknown'}</code>, remaining requests <code>{evidence.final.remainingRequests ?? 'unknown'}</code>{evidence.parameters ? ` of ${evidence.parameters.maxRequests}` : ''}{evidence.final.paused ? <> · paused in <ExplorerLink explorer={lasna} kind="tx" value={evidence.final.paused.transaction} label="Pause transaction" /></> : null}</dd></div>
      {evidence.verify ? <div><dt>Receipts</dt><dd>{evidence.verify.finalizedCount}/{evidence.verify.total} at or below the finalized head · final phase {evidence.epoch.finalPhase ?? evidence.verify.phase}</dd></div> : null}
    </dl>
    {evidence.finding ? <section className="finding" aria-labelledby="reactive-finding">
      <h3 id="reactive-finding">Finding: {evidence.finding.summary}</h3>
      {evidence.finding.ticks.map((tick) => <p key={tick.cronTransaction}>
        Cron tick in block {formatInteger(tick.cronBlock)} (<ExplorerLink explorer={lasna} kind="tx" value={tick.cronTransaction} label="Cron transaction" />) reached <code>react()</code> in <ExplorerLink explorer={lasna} kind="tx" value={tick.reactiveTransaction} label="Reactive transaction" /> with <code>opCode = {tick.opCode}</code>, <code>topic1 = {tick.topic1}</code>, <code>dataLength = {tick.dataLength}</code>; the deployed filter requires <code>opCode == {evidence.finding?.expected.opCode}</code>, <code>topic1 == {evidence.finding?.expected.topic1}</code>, <code>data.length == {evidence.finding?.expected.dataLength}</code>. {tick.outcome}.
      </p>)}
      {evidence.finding.document ? <p><ExternalLink href={repoFile(evidence.finding.document)}>Read the retained finding</ExternalLink></p> : null}
    </section> : null}
    {evidence.monitor ? <section aria-labelledby="reactive-monitor">
      <h3 id="reactive-monitor">Read-only monitor runs</h3>
      <ul className="chip-row">{evidence.monitor.runs.map((run) => <li key={run.kind}><Chip tone={run.verdict === 'OK' ? 'signal' : 'notice'}>{run.kind}: {run.verdict}</Chip></li>)}</ul>
      {evidence.monitor.note ? <p className="fine">{evidence.monitor.note}</p> : null}
    </section> : null}
    <div className="table-wrap" role="region" aria-label="Reactive keeper transactions" tabIndex={0}>
      <table>
        <caption>Keeper transactions ({evidence.transactions.length}); manual fallback rows are labelled and are not Reactive evidence.</caption>
        <thead><tr><th scope="col">#</th><th scope="col">Stage</th><th scope="col">Chain</th><th scope="col">Transaction</th><th scope="col">Block</th><th scope="col">Finalized</th></tr></thead>
        <tbody>{evidence.transactions.map((tx) => <tr key={tx.hash} className={tx.manualFallback ? 'is-fallback' : undefined}>
          <td>{tx.index}</td>
          <th scope="row">{tx.manualFallback ? <Chip tone="notice">Manual fallback</Chip> : null} {tx.label}</th>
          <td>{tx.chain === 'lasna' ? 'Lasna' : evidence.lane}</td>
          <td><ExplorerLink explorer={tx.chain === 'lasna' ? lasna : laneExplorer} kind="tx" value={tx.hash} label={tx.label} /></td>
          <td className="mono-value">{tx.block === null ? '—' : formatInteger(tx.block)}</td>
          <td>{tx.finalized ? 'yes' : 'no'}</td>
        </tr>)}</tbody>
      </table>
    </div>
    <p className="fine">Not claimed: validator decentralization, delivery guarantees or mainnet readiness. Sources: {evidence.sources.map((source) => <code key={source.path}>{source.path} </code>)}</p>
  </article>;
}
