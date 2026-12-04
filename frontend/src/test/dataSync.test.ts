import { readFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { buildDeployments, serialise } from '../../scripts/sync-deployments.mjs';
import { buildResearch, buildStatus, readDocuments, renderResearchModule, renderStatusModule } from '../../scripts/sync-research.mjs';
import bundled from '../data/deployments.json';
import { RESEARCH } from '../data/research';
import { STATUS } from '../data/status';

const repo = resolve(process.cwd(), '..');
const readRepoJson = (path: string) => JSON.parse(readFileSync(join(repo, path), 'utf8')) as Record<string, unknown>;

describe('bundled testnet evidence', () => {
  it('is byte-identical to a fresh normalisation of ../deployments', () => {
    expect(serialise(bundled)).toBe(serialise(buildDeployments()));
  });

  it('is deterministic across repeated runs', () => {
    expect(serialise(buildDeployments())).toBe(serialise(buildDeployments()));
  });

  it('copies every lane transaction, block, gas figure and finality flag from summary.json and verify.json', () => {
    expect(bundled.lanes.map((lane) => lane.lane)).toEqual(['ethereum-sepolia', 'base-sepolia', 'unichain-sepolia']);
    for (const lane of bundled.lanes) {
      const summary = readRepoJson(`deployments/${lane.lane}/live/summary.json`) as { chainId: number; poolId: string; transactions: Array<{ hash: string; stage: string }>; contracts: { EnsembleHook: string } };
      const verify = readRepoJson(`deployments/${lane.lane}/live/verify.json`) as { finalizedHead: number; transactions: Array<{ hash: string; block: number; gasUsed: number; finalized: boolean; status: string }> };
      expect(lane.chainId).toBe(summary.chainId);
      expect(lane.poolId).toBe(summary.poolId);
      expect(lane.hook.address).toBe(summary.contracts.EnsembleHook);
      expect(lane.verify.finalizedHead).toBe(verify.finalizedHead);
      expect(lane.transactions.map((tx) => [tx.stage, tx.hash])).toEqual(summary.transactions.map((tx) => [tx.stage, tx.hash]));
      for (const tx of lane.transactions) {
        const row = verify.transactions.find((entry) => entry.hash === tx.hash)!;
        expect([tx.block, tx.gasUsed, tx.finalized, tx.status]).toEqual([row.block, row.gasUsed, row.finalized, row.status]);
      }
    }
  });

  it('derives the hook flag check from the address itself', () => {
    for (const lane of bundled.lanes) {
      expect(Number(BigInt(lane.hook.address) & 0x3fffn)).toBe(0x40);
      expect(lane.hook).toMatchObject({ low14Bits: '0x0040', afterSwapOnly: true });
    }
  });

  it('takes the revealed forecasts from the retained reveal broadcasts', () => {
    for (const lane of bundled.lanes) {
      const hashes = new Set(lane.transactions.filter((tx) => tx.stage.startsWith('reveal-')).map((tx) => tx.hash));
      expect(lane.reveals.map((reveal) => reveal.curator)).toEqual(['alice', 'bob']);
      for (const reveal of lane.reveals) {
        expect(hashes.has(reveal.tx)).toBe(true);
        expect(reveal.qWad.reduce((sum, value) => sum + BigInt(value), 0n)).toBe(10n ** 18n);
      }
    }
  });

  it('records source file digests for provenance', () => {
    for (const lane of bundled.lanes) {
      expect(lane.sources.map((source) => source.path)).toEqual(expect.arrayContaining([`deployments/${lane.lane}/live/summary.json`, `deployments/${lane.lane}/live/verify.json`]));
      for (const source of lane.sources) expect(source.sha256).toMatch(/^[0-9a-f]{64}$/);
    }
  });
});

describe('generated research and status modules', () => {
  const { readme, linkCheck } = readDocuments();

  it('match a fresh parse of README.md and docs/RESEARCH-LINK-CHECK.md', () => {
    expect(readFileSync(resolve(process.cwd(), 'src/data/research.ts'), 'utf8')).toBe(renderResearchModule(buildResearch(readme, linkCheck)));
    expect(readFileSync(resolve(process.cwd(), 'src/data/status.ts'), 'utf8')).toBe(renderStatusModule(buildStatus(readme)));
  });

  it('lists exactly the 24 README sources with links that appear verbatim in the README', () => {
    expect(RESEARCH.sources).toHaveLength(24);
    expect(RESEARCH.groups.map((group) => group.id)).toEqual(['A', 'B', 'C', 'D', 'E']);
    const counts = Object.fromEntries(RESEARCH.groups.map((group) => [group.id, RESEARCH.sources.filter((source) => source.group === group.id).length]));
    expect(counts).toEqual({ A: 6, B: 2, C: 6, D: 3, E: 7 });
    expect(new Set(RESEARCH.sources.map((source) => source.link.url)).size).toBe(24);
    for (const source of RESEARCH.sources) {
      expect(readme).toContain(`(${source.link.url})`);
      expect(readme).toContain(source.title);
    }
  });

  it('attaches a passing link-check record to every source and companion link', () => {
    const urls = RESEARCH.sources.flatMap((source) => [source.linkCheck, ...source.companions.map((companion) => companion.linkCheck)]);
    expect(urls).toHaveLength(26);
    for (const check of urls) expect(check?.titleMatch).toBe(true);
    expect(RESEARCH.linkCheck.summary[0]).toBe('26 URLs checked; 26 resolve and match their recorded identity.');
  });

  it('keeps a "We do NOT claim" boundary for every adopted source', () => {
    for (const source of RESEARCH.sources.filter((entry) => entry.group !== 'E')) {
      expect(source.detail?.fields.some((field) => field.label === 'We do NOT claim')).toBe(true);
    }
  });

  it('reads the recorded test and mutation counts from the README status table', () => {
    expect(STATUS.suites).toEqual({ forge: 288, helper: 77, coreDemo: 17, vaultDemo: 86 });
    expect(STATUS.mutations).toEqual({ cases: 14708, categories: 190 });
    expect(readme).toContain('288 Forge tests, 77 helper tests, 17 core-demo regressions and 86 Vault-demo Python tests');
  });
});
