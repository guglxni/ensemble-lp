import { probabilityScores } from './probabilityScores';

export interface ForecastWindow {
  /** Chain, hook, pool and bin-grid identity. Train within this series only. */
  series: string;
  epoch: number;
  cutoff: number;
  /** UTC seconds when this finalized label became available to a forecaster. */
  availableAt: number | null;
  seconds: number[];
  curators: number[][];
}

/** Fixed, predeclared baselines, scored against each held-out window in chronological order. */
export function forecastBenchmark(windows: ForecastWindow[]) {
  const sorted = [...windows].sort((a, b) => a.cutoff - b.cutoff || a.epoch - b.epoch);
  const seen = new Set<string>();
  for (const row of sorted) {
    const id = JSON.stringify([row.series, row.epoch]);
    if (seen.has(id)) throw new Error('Duplicate forecast window.');
    seen.add(id);
    const duration = row.seconds.reduce((a, b) => a + b, 0);
    if (
      !row.series ||
      !Number.isSafeInteger(row.epoch) ||
      row.epoch < 1 ||
      !Number.isSafeInteger(row.cutoff) ||
      row.cutoff <= 0 ||
      (row.availableAt !== null &&
        (!Number.isSafeInteger(row.availableAt) || row.availableAt <= row.cutoff)) ||
      !row.curators.length ||
      row.curators.some((q) => !probabilityScores(q, row.seconds, duration))
    ) {
      throw new Error('Incomplete forecast window.');
    }
  }
  return sorted.map((row) => {
    const history = sorted.filter(
      (prior) =>
        prior.series === row.series &&
        prior.epoch < row.epoch &&
        prior.availableAt !== null &&
        prior.availableAt < row.cutoff,
    );
    const uniform = Array<number>(5).fill(0.2);
    const equal = uniform.map(
      (_, i) => row.curators.reduce((sum, q) => sum + q[i]!, 0) / row.curators.length,
    );
    const shrunk = equal.map((q) => 0.75 * q + 0.25 * 0.2);
    // One pseudo-second per bin keeps the historical forecast positive under log scoring.
    const counts = uniform.map(
      (_, i) => 1 + history.reduce((sum, previous) => sum + previous.seconds[i]!, 0),
    );
    const total = counts.reduce((a, b) => a + b, 0);
    const duration = row.seconds.reduce((a, b) => a + b, 0);
    const scores = (q: number[]) => probabilityScores(q, row.seconds, duration)!;
    return {
      series: row.series,
      epoch: row.epoch,
      priorWindows: history.length,
      uniform: scores(uniform),
      equal: scores(equal),
      shrunk: scores(shrunk),
      trailing: history.length ? scores(counts.map((count) => count / total)) : null,
    };
  });
}
