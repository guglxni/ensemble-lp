import type { CalibrationPreviewResponse, DemoFixture, ObservationExample } from '../types/api';
import { StatusBadge } from './StatusBadge';

export type CalibrationSource = 'demo' | 'recomputed';

export function CalibrationPanel({ fixture, observation, calibration, source, stale, pending, error, onRecompute }: {
  fixture: DemoFixture;
  observation: ObservationExample;
  calibration: CalibrationPreviewResponse;
  source: CalibrationSource;
  stale: boolean;
  pending: boolean;
  error: string | null;
  onRecompute: () => void;
}) {
  const ids = calibration.forecasts.map((row) => row.curator_id);
  return <section className="panel calibration-panel" aria-labelledby="calibration-title">
    <div className="section-heading">
      <div><span className="eyebrow">04 / CALIBRATION PREVIEW</span><h2 id="calibration-title">Score against a declared example outcome</h2><p>Relative log score measures forecast calibration, not LP return.</p></div>
      <StatusBadge tone={stale ? 'notice' : 'signal'}>{stale ? 'EARLIER INPUTS' : calibration.evidence.algorithm}</StatusBadge>
    </div>
    <div className="observation-note">
      <StatusBadge tone="notice">{observation.source}</StatusBadge>
      <p>{observation.explanation} Protocol observation for this studio: not started.</p>
    </div>
    <dl className="calibration-params">
      <div><dt>Observed y (example)</dt><dd>[{calibration.observed.join(', ')}]</dd></div>
      <div><dt>Reference q0</dt><dd>[{calibration.reference.join(', ')}]</dd></div>
      <div><dt>eta · tau · loss cap D</dt><dd>{fixture.eta} · {fixture.tau} · {fixture.loss_cap_D}</dd></div>
    </dl>
    <div className="table-scroll" role="region" aria-label="Scrollable calibration score table" tabIndex={0}>
      <table aria-label="Relative log scores, bounded losses and updated influence weights">
        <thead><tr><th scope="col">Curator</th><th scope="col">Score (nats)</th><th scope="col">Loss</th><th scope="col">Next weight</th></tr></thead>
        <tbody>{ids.map((id, index) => <tr key={id}><th scope="row">{id}</th><td>{calibration.scores_relative_nats[index]}</td><td>{calibration.losses[index]}</td><td>{calibration.updated_weights[index]}</td></tr>)}</tbody>
      </table>
    </div>
    <p className="source-line"><StatusBadge tone="notice">{calibration.evidence.source}</StatusBadge><span>{source === 'demo' ? 'Server result for the canonical fixture forecasts (GET /api/v1/demo).' : 'Server result for the last successful preview inputs (POST /api/v1/calibration/preview).'}</span></p>
    {stale ? <p className="calibration-stale">The forecasts changed since this calibration was computed. Recompute to score the current server target inputs.</p> : null}
    {error ? <p className="field-error" role="alert">Calibration preview failed: {error} The previous calibration remains visible.</p> : null}
    <div className="editor-actions"><button className="button button-secondary" type="button" onClick={onRecompute} disabled={pending}>{pending ? 'Scoring…' : 'Recompute calibration for current inputs'}</button></div>
  </section>;
}
