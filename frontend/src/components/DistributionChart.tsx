import type { BinId, ForecastPreviewResponse } from '../types/api';
import { decimalToWad, formatPercent } from '../lib/decimal';
import { StatusBadge } from './StatusBadge';

const labels: Record<BinId, string> = { 'far-below': 'Far-below', below: 'Below', center: 'Center', above: 'Above', 'far-above': 'Far-above' };
export function DistributionChart({ initial, current, stale }: { initial: ForecastPreviewResponse; current: ForecastPreviewResponse; stale: boolean }) {
  const bins = initial.bins;
  const currentValues = current.aggregate_q;
  const initialValues = initial.aggregate_q;
  const width = 520;
  const rowHeight = 48;
  const barMax = 340n;
  return <section className="panel distribution-panel" aria-labelledby="distribution-title">
    <div className="section-heading"><div><span className="eyebrow">02 / AGGREGATE TARGET</span><h2 id="distribution-title">Target occupancy distribution</h2><p>Server-computed comparison · exact decimals</p></div><StatusBadge tone={stale ? 'notice' : 'signal'}>{stale ? 'STALE' : current.status}</StatusBadge></div>
    <div className="target-summary"><div><span>Target centre occupancy mass</span><strong>{formatPercent(currentValues[2]!)}</strong><span className="summary-detail">initial {formatPercent(initialValues[2]!)} <span aria-hidden="true">→</span> current {formatPercent(currentValues[2]!)}</span></div><p>target occupancy probability mass</p></div>
    <p className="chart-summary">Comparison of initial target and current synthetic target across five ordered bins. Exact decimal strings are listed below.</p>
    <svg className="distribution-svg" viewBox={`0 0 ${width} ${rowHeight * bins.length + 12}`} role="img" aria-labelledby="chart-title chart-desc">
      <title id="chart-title">Distribution comparison</title><desc id="chart-desc">Initial target bars use an outlined diamond marker and the current target uses a filled circle marker; table values below remain exact.</desc>
      {bins.map((bin, index) => {
        const y = index * rowHeight + 8;
        const old = decimalToWad(initialValues[index]!);
        const now = decimalToWad(currentValues[index]!);
        const oldWidth = Number(old * barMax / 10n ** 18n);
        const nowWidth = Number(now * barMax / 10n ** 18n);
        return <g key={bin}>
          <text x="0" y={y + 15} className="svg-bin">{labels[bin]}</text>
          <path d={`M 104 ${y + 10} l 5 5 -5 5 -5 -5 z`} className="svg-initial-marker" />
          <rect x="118" y={y + 7} width={oldWidth} height="8" rx="2" className="bar-initial" />
          <circle cx="108" cy={y + 31} r="4" className="svg-current-marker" />
          <rect x="118" y={y + 27} width={nowWidth} height="10" rx="2" className="bar-current" />
        </g>;
      })}
      <text x="118" y={rowHeight * bins.length + 8} className="svg-axis">0</text><text x="458" y={rowHeight * bins.length + 8} className="svg-axis">100%</text>
    </svg>
    <div className="chart-legend"><span><i className="legend-diamond" aria-hidden="true" /> Initial target</span><span><i className="legend-circle" aria-hidden="true" /> Current synthetic target</span></div>
    <p className="table-scroll-label">Exact target occupancy probability mass values (table scrolls horizontally on narrow screens)</p>
    <div className="table-scroll" role="region" aria-label="Scrollable exact target occupancy probability mass table" tabIndex={0}>
      <table aria-label="Exact target occupancy probability mass by bin">
        <thead><tr><th scope="col">Bin</th><th scope="col">Initial target</th><th scope="col">Current target</th></tr></thead>
        <tbody>{bins.map((bin, index) => <tr key={bin}><th scope="row">{labels[bin]}</th><td>{initialValues[index]}</td><td>{currentValues[index]}</td></tr>)}</tbody>
      </table>
    </div>
    <div className="source-line"><StatusBadge tone="notice">SYNTHETIC</StatusBadge><span>Local weighted arithmetic · not an on-chain commitment</span></div>
  </section>;
}
