import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { Site } from '../site/Site';
import { DEMO, jsonResponse } from './fixtures';

const HEALTH = { service: 'ensemblelp-local-api', version: '0.1.0', mode: 'SYNTHETIC_ONLY', chain_effects: false, status: 'ok' };

function installFetch(health: () => Promise<Response> = () => Promise.resolve(jsonResponse(HEALTH))) {
  const fetchMock = vi.fn<typeof fetch>();
  fetchMock.mockImplementation((input) => {
    if (input === '/api/v1/health') return health();
    if (input === '/api/v1/demo') return Promise.resolve(jsonResponse(DEMO));
    return Promise.resolve(jsonResponse(DEMO.changed_preview));
  });
  vi.stubGlobal('fetch', fetchMock);
  return fetchMock;
}

async function go(hash: string) {
  await act(async () => {
    window.location.hash = hash;
    window.dispatchEvent(new HashChangeEvent('hashchange'));
  });
}

describe('site shell and landing', () => {
  beforeEach(() => { window.location.hash = ''; });
  afterEach(() => {
    cleanup();
    vi.unstubAllGlobals();
    vi.unstubAllEnvs();
  });

  it('renders the hero thesis, project ID, status chips and calls to action', async () => {
    installFetch();
    render(<Site />);
    expect(screen.getByRole('heading', { level: 1, name: /Forecast the time\.\s*Inspect the liquidity\./ })).toBeInTheDocument();
    expect(screen.getAllByText('HK-UHI11-1317').length).toBeGreaterThanOrEqual(1);
    const chips = screen.getByRole('list', { name: 'Project status' });
    expect(within(chips).getByText('Testnet verified on 3 chains')).toBeInTheDocument();
    expect(within(chips).getByText('MIT')).toBeInTheDocument();
    expect(within(chips).getByText(/Uniswap v4 hook/)).toBeInTheDocument();
    const hero = screen.getByRole('region', { name: /Forecast the time/ });
    expect(within(hero).getByRole('link', { name: 'Open the live epoch' })).toHaveAttribute('href', '#/live');
    expect(within(hero).getByRole('link', { name: 'Open the forecast studio' })).toHaveAttribute('href', '#/studio');
    expect(within(hero).getByRole('link', { name: 'View finalized v1 evidence' })).toHaveAttribute('href', '#/deployments');
    expect(within(hero).getByRole('link', { name: 'Read the research' })).toHaveAttribute('href', '#/research');
    const github = within(hero).getByRole('link', { name: /GitHub repository/ });
    expect(github).toHaveAttribute('href', 'https://github.com/guglxni/ensemble-lp');
    expect(github).toHaveAttribute('rel', 'noreferrer');
    await screen.findByText('Online');
  });

  it('shows the proof ledger with evidence-derived numbers and their sources', async () => {
    installFetch();
    render(<Site />);
    const ledger = screen.getByRole('region', { name: 'Verifiable facts' });
    expect(within(ledger).getByText('90/90')).toBeInTheDocument();
    expect(within(ledger).getByText('288')).toBeInTheDocument();
    expect(within(ledger).getByText('14,708')).toBeInTheDocument();
    expect(within(ledger).getByText(/26\/26 links verified/)).toBeInTheDocument();
    expect(within(ledger).getByRole('link', { name: /deployments\/\*\/live\/verify\.json/ })).toBeInTheDocument();
    await screen.findByText('Online');
  });

  it('drives the hero instrument from retained reveals and lets the reader switch lanes', async () => {
    installFetch();
    render(<Site />);
    const lanes = screen.getAllByRole('group', { name: 'Testnet lane' })[0]!;
    expect(within(lanes).getByRole('button', { name: 'Base' })).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(within(lanes).getByRole('button', { name: 'Unichain' }));
    expect(screen.getByText('Epoch 1 · Unichain Sepolia')).toBeInTheDocument();
    expect(screen.getAllByRole('img', { name: /Alice revealed 0\.1, 0\.2, 0\.4, 0\.2, 0\.1; Bob revealed 0\.1, 0\.1, 0\.2, 0\.25, 0\.35/ }).length).toBeGreaterThan(0);
    await screen.findByText('Online');
  });

  it('reports the local API online without a synthetic label', async () => {
    const fetchMock = installFetch();
    render(<Site />);
    expect(screen.getByText('Checking')).toBeInTheDocument();
    expect(await screen.findByText('Online')).toBeInTheDocument();
    const api = screen.getByRole('region', { name: 'Running right now.' });
    expect(within(api).getByText('local API')).toBeInTheDocument();
    expect(within(api).queryByText(/synthetic/i)).not.toBeInTheDocument();
    expect(screen.getByText(/Local dev/)).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith('/api/v1/health', expect.objectContaining({ signal: expect.any(AbortSignal) }));
  });

  it('shows offline honestly and recovers on a manual re-check', async () => {
    let healthy = false;
    installFetch(() => (healthy ? Promise.resolve(jsonResponse(HEALTH)) : Promise.reject(new Error('Network down'))));
    render(<Site />);
    expect(await screen.findByText('Offline')).toBeInTheDocument();
    expect(screen.getByText(/Network down/)).toBeInTheDocument();
    healthy = true;
    fireEvent.click(screen.getByRole('button', { name: 'Check again' }));
    expect(await screen.findByText('Online')).toBeInTheDocument();
  });

  it('treats a health body that claims chain effects as offline, not online', async () => {
    installFetch(() => Promise.resolve(jsonResponse({ ...HEALTH, chain_effects: true })));
    render(<Site />);
    expect(await screen.findByText('Offline')).toBeInTheDocument();
    expect(screen.queryByText('Online')).not.toBeInTheDocument();
  });

  it('shows a deploying placeholder until a hosted URL is configured', async () => {
    installFetch();
    render(<Site />);
    expect(screen.getByText('Deploying')).toBeInTheDocument();
    await screen.findByText('Online');
  });

  it('shows the configured hosted URL', async () => {
    vi.stubEnv('VITE_HOSTED_URL', 'https://ensemblelp.example.test/some/path');
    installFetch();
    render(<Site />);
    expect(screen.getByRole('link', { name: /ensemblelp\.example\.test/ })).toHaveAttribute('href', 'https://ensemblelp.example.test');
    expect(screen.queryByText('Deploying')).not.toBeInTheDocument();
    await screen.findByText('Online');
  });

  it('ignores a non-http hosted URL', async () => {
    vi.stubEnv('VITE_HOSTED_URL', 'javascript:alert(1)');
    installFetch();
    render(<Site />);
    expect(screen.getByText('Deploying')).toBeInTheDocument();
    await screen.findByText('Online');
  });

  it('uses this origin as the hosted URL in the hosted build', async () => {
    vi.stubEnv('VITE_HOSTED_DEMO', 'true');
    installFetch();
    render(<Site />);
    expect(screen.getByText('You are on the hosted demo now.')).toBeInTheDocument();
    expect(screen.getByText('Forecast studio · live epoch')).toBeInTheDocument();
    expect(screen.queryByText(/synthetic studio|synthetic fixture|SYNTHETIC/)).not.toBeInTheDocument();
    await screen.findByText('Online');
  });

  it('routes to deployments, research and the studio by hash and focuses the new heading', async () => {
    installFetch();
    render(<Site />);
    await screen.findByText('Online');
    await go('#/deployments');
    const deployments = await screen.findByRole('heading', { level: 1, name: 'On-chain deployments' });
    await waitFor(() => expect(deployments).toHaveFocus());
    expect(document.title).toBe('On-chain deployments · EnsembleLP');
    expect(screen.getByRole('link', { name: 'Deployments' })).toHaveAttribute('aria-current', 'page');
    await go('#/research');
    expect(await screen.findByRole('heading', { level: 1, name: 'Research foundations' })).toBeInTheDocument();
    await go('#/studio');
    const studio = await screen.findByRole('heading', { level: 1, name: 'Commit the five bins.' });
    await waitFor(() => expect(studio).toHaveFocus());
    expect(screen.getByText(/0xb4904CF42970487C3fD53f7faA7546E6f2ecc040/i)).toBeInTheDocument();
    expect(screen.getByText(/Swaps count only after activate/)).toBeInTheDocument();
    expect(screen.queryByText(/synthetic/i)).not.toBeInTheDocument();
    expect(document.title).toBe('Forecast studio · EnsembleLP');
  });

  it('offers a skip link and a labelled primary navigation with a mobile menu toggle', async () => {
    installFetch();
    render(<Site />);
    const skip = screen.getByRole('link', { name: 'Skip to content' });
    fireEvent.click(skip);
    expect(document.getElementById('main')).toHaveFocus();
    const toggle = screen.getByRole('button', { name: 'Menu' });
    expect(toggle).toHaveAttribute('aria-expanded', 'false');
    fireEvent.click(toggle);
    expect(toggle).toHaveAttribute('aria-expanded', 'true');
    expect(screen.getByRole('navigation', { name: 'Primary' })).toBeInTheDocument();
    await screen.findByText('Online');
  });

  it('keeps the footer facts: project ID, MIT licence and repository link', async () => {
    installFetch();
    render(<Site />);
    const footer = screen.getByRole('contentinfo');
    expect(within(footer).getByText(/HK-UHI11-1317 · UHI11 · Active Management and Curation/)).toBeInTheDocument();
    expect(within(footer).getByRole('link', { name: /MIT License/ })).toHaveAttribute('href', '/docs/LICENSE');
    for (const [name, href] of [
      ['Judge guide', '/docs/JUDGE_GUIDE.md'],
      ['Live system', '/docs/LIVE_SYSTEM.md'],
      ['README', '/docs/README.md'],
      ['MATH.md', '/docs/MATH.md'],
      ['Testnet record', '/docs/TESTNET.md'],
      ['Security', '/docs/SECURITY.md'],
      ['API contract', '/docs/development/API-CONTRACT.md'],
      ['Frontend design brief', '/docs/UI-UX.md'],
    ] as const) {
      expect(within(footer).getByRole('link', { name: new RegExp(name) })).toHaveAttribute('href', href);
    }
    expect(within(footer).getByText(/Not audited/)).toBeInTheDocument();
    await screen.findByText('Online');
  });

  it('states the boundaries, including that no Reactive automation is claimed without evidence', async () => {
    installFetch();
    render(<Site />);
    const boundaries = screen.getByRole('region', { name: 'Honest by construction.' });
    for (const title of ['Testnet only', 'Mock tokens, demo marks', 'Not audited', 'No yield or return claims', 'Live epoch']) {
      expect(within(boundaries).getByRole('heading', { name: title })).toBeInTheDocument();
    }
    expect(within(boundaries).getByText(/A Reactive callback closing an epoch is not proven by the retained evidence/)).toBeInTheDocument();
    await screen.findByText('Online');
  });
});
