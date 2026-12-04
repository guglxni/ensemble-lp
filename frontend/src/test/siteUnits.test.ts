import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { parseHealthResponse, ResponseValidationError } from '../api/parsers';
import { formatUnixUtc, plural, shortHex } from '../lib/format';
import { configuredHostedUrl, hostedDemoUrl, repoFile, runtimeEnvironment } from '../site/config';
import { hostedEntryHash, href, parseRoute } from '../site/router';

afterEach(() => vi.unstubAllEnvs());

describe('hash routes', () => {
  it('parses views, lanes, research groups and landing sections', () => {
    expect(parseRoute('')).toEqual({ view: 'home', param: null });
    expect(parseRoute('#/')).toEqual({ view: 'home', param: null });
    expect(parseRoute('#/how')).toEqual({ view: 'home', param: 'how' });
    expect(parseRoute('#/live')).toEqual({ view: 'live', param: null });
    expect(parseRoute('#/live/ethereum-sepolia')).toEqual({ view: 'live', param: 'ethereum-sepolia' });
    expect(parseRoute('#/live/nope')).toEqual({ view: 'live', param: null });
    expect(parseRoute('#/studio')).toEqual({ view: 'studio', param: null });
    expect(parseRoute('#/deployments')).toEqual({ view: 'deployments', param: null });
    expect(parseRoute('#/deployments/base-sepolia')).toEqual({ view: 'deployments', param: 'base-sepolia' });
    expect(parseRoute('#/research/C')).toEqual({ view: 'research', param: 'C' });
    expect(parseRoute('#/nowhere')).toEqual({ view: 'home', param: null });
    expect(parseRoute('#studio')).toEqual({ view: 'studio', param: null });
  });

  it('builds the same hrefs it parses', () => {
    for (const link of [href.studio(), href.deployments('unichain-sepolia'), href.research('A'), href.section('evidence')]) {
      expect(parseRoute(link).view).not.toBeUndefined();
    }
    expect(parseRoute(href.deployments('unichain-sepolia')).param).toBe('unichain-sepolia');
  });

  it('opens the wallet epoch for a hosted visitor who has not picked a route', () => {
    expect(hostedEntryHash('', true)).toBe('#/live');
    expect(hostedEntryHash('#', true)).toBe('#/live');
    expect(hostedEntryHash('#/', true)).toBe('#/live');
    expect(hostedEntryHash('#/studio', true)).toBeNull();
    expect(hostedEntryHash('#/live', true)).toBeNull();
    expect(hostedEntryHash('', false)).toBeNull();
    expect(hostedEntryHash('#/', false)).toBeNull();
  });
});

describe('runtime configuration', () => {
  it('maps repository paths to blob or tree URLs on main', () => {
    expect(repoFile('docs/TESTNET.md')).toBe('https://github.com/guglxni/ensemble-lp/blob/main/docs/TESTNET.md');
    expect(repoFile('./deployments')).toBe('https://github.com/guglxni/ensemble-lp/tree/main/deployments');
    expect(repoFile('LICENSE')).toBe('https://github.com/guglxni/ensemble-lp/blob/main/LICENSE');
  });

  it('detects local development hosts', () => {
    expect(runtimeEnvironment({ hostname: 'localhost' })).toBe('local');
    expect(runtimeEnvironment({ hostname: '127.0.0.1' })).toBe('local');
    expect(runtimeEnvironment({ hostname: 'ensemblelp.example.test' })).toBe('preview');
    vi.stubEnv('VITE_HOSTED_DEMO', 'true');
    expect(runtimeEnvironment({ hostname: 'ensemblelp.example.test' })).toBe('hosted');
  });

  it('accepts only http(s) hosted URLs and falls back to this origin only in the hosted build', () => {
    expect(configuredHostedUrl()).toBeNull();
    expect(hostedDemoUrl({ origin: 'https://here.test' })).toBeNull();
    vi.stubEnv('VITE_HOSTED_URL', 'ftp://nope.test');
    expect(configuredHostedUrl()).toBeNull();
    vi.stubEnv('VITE_HOSTED_URL', 'https://demo.test/path?q=1');
    expect(configuredHostedUrl()).toBe('https://demo.test');
    vi.stubEnv('VITE_HOSTED_URL', '');
    vi.stubEnv('VITE_HOSTED_DEMO', 'true');
    expect(hostedDemoUrl({ origin: 'https://here.test' })).toBe('https://here.test');
  });
});

describe('health response parser', () => {
  const ok = { service: 'ensemblelp-local-api', version: '0.1.0', mode: 'SYNTHETIC_ONLY', chain_effects: false, status: 'ok' };
  it('accepts the contract response', () => {
    expect(parseHealthResponse(ok)).toEqual(ok);
    const hosted = { service: 'ensemblelp-web', version: '0.1.0', mode: 'WALLET_DEMO', chain_effects: false, status: 'ok' };
    expect(parseHealthResponse(hosted)).toEqual(hosted);
  });
  it.each([
    ['mode', { ...ok, mode: 'LIVE' }],
    ['chain_effects', { ...ok, chain_effects: true }],
    ['status', { ...ok, status: 'degraded' }],
    ['service', { ...ok, service: '' }],
  ])('rejects a response with a wrong %s', (_field, body) => {
    expect(() => parseHealthResponse(body)).toThrow(ResponseValidationError);
  });
});

describe('formatting helpers', () => {
  it('formats chain time in UTC and shortens hashes', () => {
    expect(formatUnixUtc(1796240232)).toBe('2026-12-02 19:37:12 UTC');
    expect(shortHex('0x26E1868D9A037C642DC85e9f96874Bb9858d4040')).toBe('0x26E186…4040');
    expect(plural(1, 'transaction')).toBe('1 transaction');
    expect(plural(30, 'transaction')).toBe('30 transactions');
  });
});

function luminance(hex: string): number {
  const channels = [1, 3, 5].map((index) => parseInt(hex.slice(index, index + 2), 16) / 255).map((value) => (value <= 0.03928 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4));
  return 0.2126 * channels[0]! + 0.7152 * channels[1]! + 0.0722 * channels[2]!;
}
function contrast(a: string, b: string): number {
  const [high, low] = [luminance(a), luminance(b)].sort((x, y) => y - x) as [number, number];
  return (high + 0.05) / (low + 0.05);
}

describe('design tokens', () => {
  const css = readFileSync(resolve(process.cwd(), 'src/styles/tokens.css'), 'utf8');
  const token = (name: string) => new RegExp(`--${name}:\\s*(#[0-9a-f]{6})`, 'i').exec(css)?.[1] ?? '';

  it('keeps text tokens at WCAG AA (4.5:1) on every surface', () => {
    for (const surface of ['ink-0', 'ink-1', 'ink-2', 'ink-3']) {
      for (const text of ['text', 'muted', 'label', 'signal', 'alice', 'bob', 'notice', 'danger']) {
        expect(contrast(token(text), token(surface)), `${text} on ${surface}`).toBeGreaterThanOrEqual(4.5);
      }
    }
  });

  it('keeps control boundaries at 3:1 and the primary button label readable', () => {
    expect(contrast(token('line-strong'), token('ink-0'))).toBeGreaterThanOrEqual(3);
    expect(contrast(token('signal-ink'), token('signal'))).toBeGreaterThanOrEqual(7);
  });

  it('removes nonessential motion under prefers-reduced-motion', () => {
    const site = readFileSync(resolve(process.cwd(), 'src/styles/site.css'), 'utf8');
    const block = site.slice(site.indexOf('@media (prefers-reduced-motion: reduce)'));
    expect(block).toMatch(/\.hero-copy > \*, \.hero-figure, \.stepper-panel \{ animation: none !important; \}/);
  });
});
