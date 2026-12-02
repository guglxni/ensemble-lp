import type { ExecutionState } from '../types/api';
import { StatusBadge } from './StatusBadge';
export function ExecutionPanel({ execution }: { execution: ExecutionState }) {
  return <section className="panel execution-panel" aria-labelledby="execution-title">
    <div className="section-heading"><div><span className="eyebrow">03 / TARGET ≠ EXECUTION</span><h2 id="execution-title">Execution boundary</h2><p>A computed target is not an allocation.</p></div><StatusBadge>{execution.allocation_status}</StatusBadge></div>
    <div className="execution-grid">
      <section className="execution-column target-column" aria-label="Mathematical target"><span className="eyebrow">MATHEMATICAL</span><h3>Target</h3><p>Server-computed synthetic forecast target.</p><StatusBadge tone="signal">SYNTHETIC TARGET</StatusBadge></section>
      <section className="execution-column actual-column" aria-label="Actual execution state"><span className="eyebrow">ACTUAL STATE</span><h3>No allocation attempted</h3><p>No v4 adapter is connected in this local slice.</p>
        <dl className="evidence-rows">
          <div><dt>Allocation</dt><dd>{execution.allocation_status}</dd></div>
          <div><dt>Transaction</dt><dd>{execution.transaction_hash === null ? 'No transaction' : execution.transaction_hash}</dd></div>
          <div><dt>Observation</dt><dd>{execution.observation_status}</dd></div>
          <div><dt>Economics</dt><dd>{execution.economics_status}</dd></div>
        </dl>
        <p className="empty-reason">No actual position records were supplied.</p>
        <p className="empty-reason">No actual liquidity records were supplied.</p>
      </section>
    </div>
  </section>;
}
