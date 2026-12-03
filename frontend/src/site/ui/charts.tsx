import { useEffect, useId, useRef, useState } from 'react';
import type { LaneDeployment } from '../../data/types';
import { occupancy } from '../../data/deployments';
import { formatPercent } from '../../lib/decimal';
import { formatInteger, formatUnixUtc } from '../../lib/format';
import { BIN_LABELS } from '../lifecycle';
import { ExplorerLink } from './primitives';

export type SeriesStyle = 'fill' | 'outline' | 'diamond' | 'circle';
export interface BinSeries {
  key: string;
  label: string;
  values: number[];
  style: SeriesStyle;
  tone: 'signal' | 'alice' | 'bob' | 'muted' | 'observed';
}

const SHORT = ['far-below', 'below', 'center', 'above', 'far-above'];

/** Compact five-bin chart. Values are shares in [0, 1]; callers always render an exact table or text beside it. */
export function FiveBins({ series, label, height = 132, showLabels = true }: { series: BinSeries[]; label: string; height?: number; showLabels?: boolean }) {
  const width = 320;
  const base = height - (showLabels ? 22 : 6);
  const top = 8;
  const span = base - top;
  const column = width / 5;
  const bars = series.filter((entry) => entry.style === 'fill' || entry.style === 'outline');
  const markers = series.filter((entry) => entry.style === 'diamond' || entry.style === 'circle');
  return <svg className="five-bins" viewBox={`0 0 ${width} ${height}`} role="img" aria-label={label} preserveAspectRatio="xMidYMid meet">
    {[0.25, 0.5, 0.75, 1].map((tick) => <line key={tick} x1="0" x2={width} y1={base - tick * span} y2={base - tick * span} className="grid-line" />)}
    <line x1="0" x2={width} y1={base} y2={base} className="axis-line" />
    {SHORT.map((bin, index) => {
      const x = index * column;
      const barWidth = bars.length > 1 ? 18 : 30;
      const startX = x + column / 2 - (bars.length * barWidth + (bars.length - 1) * 4) / 2;
      return <g key={bin}>
        {bars.map((entry, barIndex) => {
          const value = Math.max(0, Math.min(1, entry.values[index] ?? 0));
          const h = value * span;
          return <rect key={entry.key} x={startX + barIndex * (barWidth + 4)} y={base - h} width={barWidth} height={Math.max(h, 0)} rx="5" className={`bar bar-${entry.style} tone-${entry.tone}`} />;
        })}
        {markers.map((entry, markerIndex) => {
          const value = Math.max(0, Math.min(1, entry.values[index] ?? 0));
          const cx = x + column / 2 + (markers.length > 1 ? (markerIndex === 0 ? -9 : 9) : 0);
          const cy = base - value * span;
          return entry.style === 'diamond'
            ? <path key={entry.key} d={`M ${cx} ${cy - 6} l 6 6 -6 6 -6 -6 z`} className={`marker marker-diamond tone-${entry.tone}`} />
            : <circle key={entry.key} cx={cx} cy={cy} r="5" className={`marker marker-circle tone-${entry.tone}`} />;
        })}
        {showLabels ? <text x={x + column / 2} y={height - 6} textAnchor="middle" className="bin-label">{bin}</text> : null}
      </g>;
    })}
  </svg>;
}

export function SeriesLegend({ series }: { series: BinSeries[] }) {
  return <ul className="series-legend">
    {series.map((entry) => <li key={entry.key}><span className={`legend-key legend-${entry.style} tone-${entry.tone}`} aria-hidden="true" />{entry.label}</li>)}
  </ul>;
}

function toShares(values: readonly string[]): number[] {
  return values.map((value) => Number(value));
}

/** True when the observed element is narrower than `threshold` px; stays false where ResizeObserver is unavailable. */
function useNarrow<T extends HTMLElement>(threshold: number) {
  const ref = useRef<T | null>(null);
  const [narrow, setNarrow] = useState(false);
  useEffect(() => {
    const node = ref.current;
    if (!node || typeof ResizeObserver === 'undefined') return;
    const observer = new ResizeObserver(([entry]) => setNarrow((entry?.contentRect.width ?? threshold) < threshold));
    observer.observe(node);
    return () => observer.disconnect();
  }, [threshold]);
  return [ref, narrow] as const;
}

/**
 * The hero instrument: the two curator forecasts revealed on chain against the tick time the hook actually measured.
 * Everything drawn comes from deployments.json (reveal broadcasts and finalEpochState.elapsedSeconds).
 */
export function OccupancyInstrument({ lanes }: { lanes: LaneDeployment[] }) {
  const [frame, narrow] = useNarrow<HTMLDivElement>(520);
  const [selected, setSelected] = useState(lanes.find((lane) => lane.lane === 'base-sepolia')?.lane ?? lanes[0]?.lane ?? '');
  const titleId = useId();
  const descId = useId();
  const lane = lanes.find((entry) => entry.lane === selected);
  if (!lane) return <p className="empty-state">No retained testnet run is bundled in this build.</p>;
  const measured = occupancy(lane);
  const alice = lane.reveals.find((reveal) => reveal.curator === 'alice');
  const bob = lane.reveals.find((reveal) => reveal.curator === 'bob');
  const width = narrow ? 380 : 640;
  const height = narrow ? 300 : 320;
  const base = narrow ? 238 : 262;
  const top = 26;
  const span = base - top;
  const left = narrow ? 44 : 48;
  const column = (width - left - 8) / 5;
  const half = narrow ? 13 : 20;
  const offset = narrow ? 22 : 34;
  const centreIndex = measured.reduce((best, entry, index, all) => (entry.seconds > (all[best]?.seconds ?? -1) ? index : best), 0);
  const peak = measured[centreIndex];
  return <div className={`instrument${narrow ? ' is-narrow' : ''}`} ref={frame}>
    <div className="instrument-bar">
      <p className="instrument-title" id={titleId}>Epoch {lane.epoch.epoch} · {lane.name}</p>
      {lanes.length > 1 ? <div className="segmented" role="group" aria-label="Testnet lane">
        {lanes.map((entry) => <button key={entry.lane} type="button" aria-pressed={entry.lane === selected} onClick={() => setSelected(entry.lane)}>{entry.short}</button>)}
      </div> : null}
    </div>
    <svg className="instrument-svg" viewBox={`0 0 ${width} ${height}`} role="img" aria-labelledby={`${titleId} ${descId}`}>
      <desc id={descId}>
        {`Revealed forecasts and measured occupancy on ${lane.name}. Alice revealed ${alice?.q.join(', ')}; Bob revealed ${bob?.q.join(', ')}. The hook measured elapsed seconds ${lane.epoch.elapsedSeconds.join(', ')} over a ${lane.epoch.observationSeconds}-second window.`}
      </desc>
      {[0, 0.25, 0.5, 0.75, 1].map((tick) => <g key={tick}>
        <line x1={left} x2={width - 8} y1={base - tick * span} y2={base - tick * span} className={tick === 0 ? 'axis-line' : 'grid-line'} />
        <text x={left - 6} y={base - tick * span + 4} textAnchor="end" className="axis-label">{tick === 0 ? '0' : `${tick * 100}%`}</text>
      </g>)}
      {measured.map((entry, index) => {
        const x = left + index * column;
        const cx = x + column / 2;
        const h = entry.share * span;
        const a = Number(alice?.q[index] ?? 0);
        const b = Number(bob?.q[index] ?? 0);
        return <g key={BIN_LABELS[index]}>
          <rect x={cx - half} y={base - h} width={half * 2} height={h} rx={narrow ? 7 : 10} className="bar-measured" />
          {h === 0 ? <rect x={cx - half} y={base - 3} width={half * 2} height="3" rx="1.5" className="bar-measured-empty" /> : null}
          <line x1={cx - offset} x2={cx - offset} y1={base} y2={base - a * span} className="stem stem-alice" />
          <path d={`M ${cx - offset} ${base - a * span - 7} l 7 7 -7 7 -7 -7 z`} className="marker marker-diamond tone-alice" />
          <line x1={cx + offset} x2={cx + offset} y1={base} y2={base - b * span} className="stem stem-bob" />
          <circle cx={cx + offset} cy={base - b * span} r="6" className="marker marker-circle tone-bob" />
          <text x={cx} y={base + 24} textAnchor="middle" className="bin-label">{BIN_LABELS[index]}</text>
          <text x={cx} y={base + 40} textAnchor="middle" className="bin-seconds">{entry.seconds} s</text>
        </g>;
      })}
      {peak && peak.seconds > 0 ? <text x={left + centreIndex * column + column / 2} y={base - peak.share * span - 10} textAnchor="middle" className="peak-label">{`${peak.seconds} of ${lane.epoch.observationSeconds} s`}</text> : null}
    </svg>
    <ul className="series-legend instrument-legend">
      <li><span className="legend-key legend-fill tone-signal" aria-hidden="true" />Measured tick time y = elapsedSeconds / T</li>
      <li><span className="legend-key legend-diamond tone-alice" aria-hidden="true" />Alice revealed q</li>
      <li><span className="legend-key legend-circle tone-bob" aria-hidden="true" />Bob revealed q</li>
    </ul>
    <details className="instrument-exact">
      <summary>Exact values and sources</summary>
      <div className="table-wrap" role="region" aria-label="Exact revealed forecasts and measured occupancy" tabIndex={0}>
        <table>
          <caption className="sr-only">Revealed forecasts and measured occupancy, {lane.name}</caption>
          <thead><tr><th scope="col">Bin</th><th scope="col">Alice q</th><th scope="col">Bob q</th><th scope="col">Elapsed seconds</th></tr></thead>
          <tbody>{BIN_LABELS.map((bin, index) => <tr key={bin}><th scope="row">{bin}</th><td>{alice ? formatPercent(alice.q[index] ?? '0') : '—'}</td><td>{bob ? formatPercent(bob.q[index] ?? '0') : '—'}</td><td>{formatInteger(lane.epoch.elapsedSeconds[index] ?? 0)}</td></tr>)}</tbody>
        </table>
      </div>
      <p className="fine">
        Window {formatUnixUtc(lane.epoch.observationStartedAt)} to {formatUnixUtc(lane.epoch.observationEndsAt)} (exclusive end), {lane.epoch.swapCount} observed swaps.
        Reveals: {alice ? <ExplorerLink explorer={lane.explorer} kind="tx" value={alice.tx} label="Alice reveal transaction" /> : null}{' '}
        {bob ? <ExplorerLink explorer={lane.explorer} kind="tx" value={bob.tx} label="Bob reveal transaction" /> : null}.
        Source: <code>deployments/{lane.lane}/live/</code>. Testnet tokens are mintable mocks; this is occupancy evidence, not a return.
      </p>
    </details>
  </div>;
}

export function sharesOf(values: readonly string[]): number[] {
  return toShares(values);
}
