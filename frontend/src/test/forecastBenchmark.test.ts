import { describe, expect, it } from 'vitest';
import { forecastBenchmark, type ForecastWindow } from '../lib/forecastBenchmark';

const window = (epoch: number, cutoff: number, availableAt: number | null): ForecastWindow => ({
  series: 'one-pool-and-grid',
  epoch,
  cutoff,
  availableAt,
  seconds: [90, 0, 0, 0, 10],
  curators: [[0.5, 0.1, 0.1, 0.1, 0.2]],
});

describe('walk-forward forecast baselines', () => {
  it('purges unreleased, simultaneous and cross-pool outcomes even when records arrive out of order', () => {
    const target = window(5, 100, null);
    const rows = forecastBenchmark([
      target,
      window(1, 10, 50),
      window(2, 11, null),
      window(3, 12, 100),
      window(4, 15, 101),
      { ...window(1, 1, 20), series: 'other-grid' },
    ]);
    const score = rows.find((row) => row.epoch === target.epoch)!;
    expect(score.priorWindows).toBe(1);
    expect(score.trailing!.logSkill).toBeCloseTo(
      0.9 * Math.log(91 / 105 / 0.2) + 0.1 * Math.log(11 / 105 / 0.2),
    );
    expect(rows[0]!.trailing).toBeNull();
    expect(score.uniform.logSkill).toBe(0);
  });

  it('rejects duplicate identities, impossible availability and incomplete windows', () => {
    const first = window(1, 10, 20);
    expect(() => forecastBenchmark([first, first])).toThrow(/Duplicate/);
    expect(() => forecastBenchmark([{ ...first, availableAt: 9 }])).toThrow(/Incomplete/);
    expect(() => forecastBenchmark([{ ...first, curators: [] }])).toThrow(/Incomplete/);
  });
});
