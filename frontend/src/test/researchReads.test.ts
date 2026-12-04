import { describe, expect, it } from 'vitest';
import { referenceMark, routeCount, standardFee } from '../live/researchReads';
import { probabilityScores } from '../lib/probabilityScores';

describe('research observations', () => {
  it('accepts zero standard fees and rejects ambiguous fees', () => {
    const row = { finalityThreshold: 2000, minimumFee: 0 };
    expect(standardFee([row])).toBe(0);
    expect(() => standardFee([row, row])).toThrow();
    expect(() => standardFee([{ ...row, minimumFee: null }])).toThrow();
  });
  it('distinguishes empty routes from an invalid response', () => {
    expect(routeCount([])).toBe(0);
    expect(() => routeCount({})).toThrow();
    expect(() => routeCount([{ originChainId: 1 }])).toThrow();
  });
  it('requires a complete, fresh reference round', () => {
    const round = [2n, 250025n, 10n, 15n, 2n] as const;
    expect(referenceMark(round, 2, 20n, 22n)).toBe('2500.25');
    expect(() => referenceMark(round, 2, 20n, 90000n)).toThrow();
    expect(() => referenceMark(round, 2, 14n, 22n)).toThrow();
    expect(() => referenceMark([2n, 250025n, 16n, 15n, 2n], 2, 20n, 22n)).toThrow();
  });
  it('scores observed seconds as categorical outcomes and excludes incomplete windows', () => {
    const uniform = Array(5).fill(0.2);
    const scores = probabilityScores(uniform, [0, 0, 10, 0, 0], 10)!;
    expect(scores.brier).toBeCloseTo(0.8);
    expect(scores.logSkill).toBe(0);
    expect(scores.ranked).toBeCloseTo(0.1);
    expect(probabilityScores(uniform, [0, 0, 9, 0, 0], 10)).toBeNull();
  });
});
