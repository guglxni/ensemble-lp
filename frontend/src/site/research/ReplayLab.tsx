import { useId, useState } from 'react';
import { DEPLOYMENTS, laneVerified } from '../../data/deployments';
import corpus from '../../data/epoch-replay.json';
import { formatEther } from 'viem';
import { forecastBenchmark } from '../../lib/forecastBenchmark';
import { probabilityScores } from '../../lib/probabilityScores';
import { BIN_LABELS } from '../../live/forecastForm';
import { href } from '../router';

const seriesFor = (lane: (typeof DEPLOYMENTS.lanes)[number]) =>
  [lane.chainId, lane.hook.address, lane.poolId, lane.epoch.gridHash].join('/');

const benchmarks = forecastBenchmark(
  DEPLOYMENTS.lanes.filter(laneVerified).map((lane) => ({
    series: seriesFor(lane),
    epoch: lane.epoch.epoch,
    cutoff: lane.epoch.commitDeadline,
    // The retained verification snapshot has a block height but no wall-clock time of label availability.
    availableAt: corpus.epochs.find((record) => record.lane === lane.lane && record.epoch === lane.epoch.epoch)?.finalityObservedAt ?? null,
    seconds: lane.epoch.elapsedSeconds,
    curators: lane.reveals.map((row) => row.q.map(Number)),
  })),
);

function ReceiptReplay({ record, explorer }: { record: (typeof corpus.epochs)[number]; explorer: string }) {
  const { costs } = record;
  return (
    <details className="benchmark-details">
      <summary>Reconstructed occupancy and execution costs</summary>
      <p className="fine">
        {record.intervals.length} dwell intervals and {record.swaps.length} swaps reproduce the retained finalized epoch.
        Cost coverage is {costs.receiptCount}/{costs.expectedReceipts} receipts from opening through unwind.
      </p>
      <dl className="replay-scores">
        <div><dt>Execution on matched receipts</dt><dd>{formatEther(BigInt(costs.executionWei))} <small>ETH</small></dd></div>
        <div><dt>L1 data on matched receipts</dt><dd>{costs.l1DataWei === null ? 'Unavailable' : <>{formatEther(BigInt(costs.l1DataWei))} <small>ETH</small></>}</dd></div>
        <div><dt>Net LP return</dt><dd>Unavailable</dd></div>
      </dl>
      <p className="fine">The pool uses mock assets and has no independently marked portfolio. These receipts establish execution costs in testnet ETH.</p>
      <ul className="plain-list">
        {record.intervals.map((interval) => (
          <li key={`${interval.txHash}:${interval.logIndex}`}>
            <a target="_blank" rel="noreferrer" href={`${explorer}/tx/${interval.txHash}`}>
              {interval.to - interval.from}s at tick {interval.tick} · {BIN_LABELS[interval.bin]}
            </a>
          </li>
        ))}
      </ul>
    </details>
  );
}

export function ReplayLab() {
  const lanes = DEPLOYMENTS.lanes.filter(laneVerified);
  const [slug, setSlug] = useState(lanes[0]?.lane);
  const [weight, setWeight] = useState(50);
  const lane = lanes.find((item) => item.lane === slug);
  const alice = lane?.reveals.find((row) => row.curator === 'alice');
  const bob = lane?.reveals.find((row) => row.curator === 'bob');
  const id = useId();
  if (!lane || !alice || !bob) return null;
  const q = alice.q.map(
    (p, i) => (Number(p) * weight) / 100 + (Number(bob.q[i]) * (100 - weight)) / 100,
  );
  const scores = probabilityScores(q, lane.epoch.elapsedSeconds, lane.epoch.observationSeconds);
  const benchmark = benchmarks.find(
    (row) => row.series === seriesFor(lane) && row.epoch === lane.epoch.epoch,
  );
  const evidence = corpus.epochs.find((row) => row.chainId === lane.chainId && row.poolId === lane.poolId && row.configHash === lane.epoch.configHash);
  if (!scores || !benchmark) return null;
  return (
    <section className="block replay-lab" aria-labelledby="replay-title">
      <div className="replay-copy">
        <p className="eyebrow">Recorded epoch / Model comparison</p>
        <h2 id="replay-title">Replay the forecast.</h2>
        <p>
          Adjust Alice and Bob’s weights and score their combined forecast against the pool’s measured
          occupancy. One epoch is a worked comparison.
        </p>
        <label htmlFor={id}>Observation window</label>
        <select id={id} value={slug} onChange={(e) => setSlug(e.target.value)}>
          {lanes.map((item) => (
            <option key={item.lane} value={item.lane}>
              {item.name} · epoch {item.epoch.epoch}
            </option>
          ))}
        </select>
        <figure className="replay-comparison">
          <figcaption>
            <span>Forecast share</span>
            <span>Observed time</span>
          </figcaption>
          <ul>
            {BIN_LABELS.map((label, i) => {
              const forecast = q[i]!;
              const observed = lane.epoch.elapsedSeconds[i]! / lane.epoch.observationSeconds;
              const values =
                label +
                ': forecast ' +
                (forecast * 100).toFixed(1) +
                '%, observed ' +
                (observed * 100).toFixed(1) +
                '%.';
              return (
                <li key={label} title={values}>
                  <div className="comparison-bars" aria-hidden="true">
                    <i style={{ transform: 'scaleY(' + forecast + ')' }} />
                    <i style={{ transform: 'scaleY(' + observed + ')' }} />
                  </div>
                  <span aria-hidden="true">{label}</span>
                  <span className="sr-only">{values}</span>
                </li>
              );
            })}
          </ul>
        </figure>
        <a href={href.deployments(slug)}>Inspect the source receipts ↗</a>
      </div>
      <div className="replay-controls">
        <label htmlFor={id + '-weight'}>Curator weights</label>
        <div className="replay-weights">
          <span>Alice {weight}%</span>
          <span>Bob {100 - weight}%</span>
        </div>
        <input
          id={id + '-weight'}
          type="range"
          min="0"
          max="100"
          step="1"
          value={weight}
          onChange={(e) => setWeight(Number(e.target.value))}
        />
        <dl className="replay-scores">
          <div>
            <dt>Log skill vs uniform</dt>
            <dd>
              {scores.logSkill.toFixed(4)} <small>nats</small>
            </dd>
          </div>
          <div>
            <dt>Time-weighted Brier</dt>
            <dd>{scores.brier.toFixed(4)}</dd>
          </div>
          <div>
            <dt>Normalized ranked probability score</dt>
            <dd>{scores.ranked.toFixed(4)}</dd>
          </div>
        </dl>
        <details className="benchmark-details">
          <summary>Compare fixed baselines</summary>
          <table>
            <caption>Measured scores for this epoch</caption>
            <thead>
              <tr>
                <th scope="col">Forecast</th>
                <th scope="col">Log skill</th>
                <th scope="col">Brier</th>
                <th scope="col">Ranked</th>
              </tr>
            </thead>
            <tbody>
              {[
                { label: 'Uniform', scores: benchmark.uniform },
                { label: 'Equal curator weights', scores: benchmark.equal },
                { label: '25% shrinkage to uniform', scores: benchmark.shrunk },
                { label: 'Trailing occupancy', scores: benchmark.trailing },
              ].map((row) => (
                <tr key={row.label}>
                  <th scope="row">{row.label}</th>
                  {row.scores ? (
                    [row.scores.logSkill, row.scores.brier, row.scores.ranked].map((value, i) => (
                      <td key={i}>{value.toFixed(4)}</td>
                    ))
                  ) : (
                    <td colSpan={3}>No eligible prior window</td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </details>
        {evidence && <ReceiptReplay record={evidence} explorer={lane.explorer} />}
        <p className="fine">
          Higher log skill and lower Brier and ranked scores indicate better forecasts. The observation
          lasted {lane.epoch.observationSeconds} seconds.
        </p>
      </div>
    </section>
  );
}
