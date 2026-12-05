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

async function go(hash: string, loadView?: () => Promise<unknown>) {
  await act(async () => {
    window.location.hash = hash;
    window.dispatchEvent(new HashChangeEvent('hashchange'));
  });
  if (loadView) {
    // Wait for the same module React.lazy imports before starting DOM assertions.
    await act(async () => { await loadView(); });
  }
}

describe('site shell and landing', () => {
  beforeEach(() => { window.location.hash = ''; });
  afterEach(() => {
    cleanup();
    vi.unstubAllGlobals();
    vi.unstubAllEnvs();
  });

  it('presents a testnet landing page and direct studio and lifecycle links', async () => {
    installFetch();
    render(<Site />);
    const hero = screen.getByRole('region', { name: /Liquidity,\s*with foresight/ });
    expect(within(hero).getByText(/Uniswap v4 · Public testnet/)).toBeInTheDocument();
    expect(within(hero).getByRole('link', { name: 'Open forecast studio' })).toHaveAttribute('href', '#/studio');
    expect(within(hero).getByRole('link', { name: 'How it works' })).toHaveAttribute('href', '#/how');
    await screen.findByText('Online');
  });

  it('links verified lane, receipt and research counts to their respective evidence', async () => {
    installFetch();
    render(<Site />);
    const ledger = screen.getByRole('region', { name: 'Verifiable facts' });
    expect(within(ledger).getByRole('link', { name: '3 Verified testnet lanes' })).toHaveAttribute('href', '#/deployments');
    expect(within(ledger).getByRole('link', { name: '90/90 Finalized testnet receipts' })).toHaveAttribute('href', '#/deployments');
    expect(within(ledger).getByRole('link', { name: /Research sources/ })).toHaveAttribute('href', '#/research');
    await screen.findByText('Online');
  });

  it('opens project details and an evidence link for every technology card', async () => {
    // JSDOM exposes dialog elements without implementing their native methods.
    const dialogPrototype = HTMLDialogElement.prototype;
    const originalMethods = Object.getOwnPropertyDescriptors(dialogPrototype);
    Object.assign(dialogPrototype, {
      showModal(this: HTMLDialogElement) {
        this.open = true;
        this.querySelector('button')?.focus();
      },
      close(this: HTMLDialogElement) {
        this.open = false;
        this.dispatchEvent(new Event('close'));
      },
    });
    try {
      installFetch();
      render(<Site />);
      await screen.findByText('Online');
      const technology = within(screen.getByRole('region', { name: 'Networks and protocols' }));
      const entries = [
        ['Uniswap v4', /afterSwap/, '#/how'],
        ['Ethereum Sepolia', /mock-token pool/, '#/deployments/ethereum-sepolia'],
        ['Base Sepolia', /separate EnsembleLP pool/, '#/deployments/base-sepolia'],
        ['Unichain Sepolia', /archived Reactive callbacks/, '#/deployments/unichain-sepolia'],
        ['Reactive Network', /Lasna testnet/, '#/deployments/reactive'],
        ['Ink', /canonical test USDC transfers/, '#/deployments'],
        ['Arbitrum', /receiving chain/, '#/deployments'],
        ['Chainlink', /ETH\/USD feed/, '#/deployments'],
        ['Circle CCTP', /burn-and-mint/, '#/deployments'],
        ['Across', /route catalogue/, '#/deployments'],
        ['Flaunch', /launch fees/, '#/deployments'],
        ['Brevis', /designated Brevis callback/, '/docs/RESEARCH-STUDIO.md'],
        ['EigenLayer', /registered EigenLayer operator set/, '/docs/RESEARCH-STUDIO.md'],
        ['Fhenix', /encrypted five-bin forecasts/, '/docs/RESEARCH-STUDIO.md'],
      ] as const;
      expect(technology.getAllByRole('button')).toHaveLength(entries.length);
      for (const [name, role, link] of entries) {
        const card = technology.getByRole('button', { name });
        expect(card).toHaveAttribute('aria-haspopup', 'dialog');
        fireEvent.click(card.querySelector('img')!);
        const dialog = screen.getByRole('dialog', { name });
        expect(dialog).toHaveAccessibleDescription(role);
        expect(within(dialog).getByRole('link')).toHaveAttribute('href', link);
        expect(window.location.hash).toBe('');
        const close = within(dialog).getByRole('button', { name: 'Close technology details' });
        expect(close).toHaveFocus();
        fireEvent.click(close);
        expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
        expect(card).toHaveFocus();
      }
    } finally {
      for (const method of ['showModal', 'close']) {
        const original = originalMethods[method];
        if (original) Object.defineProperty(dialogPrototype, method, original);
        else Reflect.deleteProperty(dialogPrototype, method);
      }
    }
  });

  it('keeps a technology popup on the same page when the native modal method is unavailable', async () => {
    installFetch();
    render(<Site />);
    await screen.findByText('Online');
    const card = screen.getByRole('button', { name: 'Reactive Network' });
    fireEvent.click(card.querySelector('img')!);
    const dialog = screen.getByRole('dialog', { name: 'Reactive Network' });
    const close = within(dialog).getByRole('button', { name: 'Close technology details' });
    const link = within(dialog).getByRole('link', { name: 'Inspect Reactive callbacks' });
    expect(dialog).toHaveAttribute('aria-modal', 'true');
    expect(close).toHaveFocus();
    fireEvent.keyDown(close, { key: 'Tab', shiftKey: true });
    expect(link).toHaveFocus();
    fireEvent.keyDown(link, { key: 'Escape' });
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    expect(card).toHaveFocus();
    expect(window.location.hash).toBe('');
  });

  it('uses retained forecasts and updates their bin shares and receipt link as the controls change', async () => {
    installFetch();
    render(<Site />);
    const surface = screen.getByRole('figure', { name: 'Forecast surface' });
    const controls = within(surface);
    expect(controls.getByRole('combobox', { name: 'Testnet' })).toHaveValue('base-sepolia');
    fireEvent.change(controls.getByRole('combobox', { name: 'Testnet' }), { target: { value: 'unichain-sepolia' } });
    expect(controls.getByRole('table', { name: /Unichain Sepolia/ })).toBeInTheDocument();
    expect(controls.getByRole('link', { name: /Inspect epoch/ })).toHaveAttribute('href', '#/deployments/unichain-sepolia');
    const slider = controls.getByRole('slider', { name: 'Curator weights' });
    fireEvent.change(slider, { target: { value: '100' } });
    expect(slider).toHaveAttribute('aria-valuetext', 'Alice 100%, Bob 0%');
    expect(controls.getByRole('row', { name: 'Forecast 10% 20% 40% 20% 10%' })).toBeInTheDocument();
    await screen.findByText('Online');
  });

  it('reports the local API online without a synthetic label', async () => {
    const fetchMock = installFetch();
    render(<Site />);
    expect(screen.getByText('Checking')).toBeInTheDocument();
    expect(await screen.findByText('Online')).toBeInTheDocument();
    fireEvent.click(screen.getByText('Service status'));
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
    fireEvent.click(screen.getByText('Service status'));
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
    fireEvent.click(screen.getByText('Service status'));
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
    await go('#/deployments', () => import('../site/deployments/DeploymentsView'));
    const deployments = await screen.findByRole('heading', { level: 1, name: 'On-chain deployments' });
    await waitFor(() => expect(deployments).toHaveFocus());
    expect(document.title).toBe('On-chain deployments · EnsembleLP');
    expect(screen.getByRole('link', { name: 'Deployments' })).toHaveAttribute('aria-current', 'page');
    await go('#/research', () => import('../site/research/ResearchView'));
    expect(await screen.findByRole('heading', { level: 1, name: 'Research foundations' })).toBeInTheDocument();
    await go('#/studio', () => import('../site/live/WalletStudio'));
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
    const nav = screen.getByRole('navigation', { name: 'Primary' });
    fireEvent.keyDown(within(nav).getByRole('link', { name: 'Research' }), { key: 'Escape' });
    expect(toggle).toHaveAttribute('aria-expanded', 'false');
    expect(toggle).toHaveFocus();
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
    await go('#/boundaries');
    const boundaries = screen.getByRole('region', { name: 'Honest by construction.' });
    expect(boundaries.closest('details')).toHaveAttribute('open');
    expect(within(boundaries).getByRole('heading', { name: 'Honest by construction.' })).toHaveFocus();
    for (const title of ['Testnet only', 'Mock tokens, demo marks', 'Not audited', 'No yield or return claims', 'Live epoch']) {
      expect(within(boundaries).getByRole('heading', { name: title })).toBeInTheDocument();
    }
    expect(within(boundaries).getByText(/older Ethereum keeper run lacks a proven callback close/)).toBeInTheDocument();
    await screen.findByText('Online');
  });
});
