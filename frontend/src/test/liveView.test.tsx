import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import { WagmiProvider } from 'wagmi';
import { wagmiConfig } from '../live/wagmi';
import { LiveView } from '../site/live/LiveView';

function renderLive(slug?: string) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <WagmiProvider config={wagmiConfig}>
      <QueryClientProvider client={client}>
        <LiveView initialSlug={slug ?? null} />
      </QueryClientProvider>
    </WagmiProvider>,
  );
}

afterEach(cleanup);

describe('live epoch page', () => {
  it('offers the same three chains and does not invent a deployment', () => {
    renderLive();
    expect(screen.getByRole('heading', { level: 1, name: 'Commit the five bins.' })).toBeInTheDocument();
    const chains = screen.getByRole('group', { name: 'Live chain' });
    const ethereum = within(chains).getByRole('button', { name: /Ethereum Sepolia/ });
    const base = within(chains).getByRole('button', { name: /Base Sepolia/ });
    const unichain = within(chains).getByRole('button', { name: /Unichain Sepolia/ });
    expect(base).toHaveAttribute('aria-pressed', 'true');
    expect(ethereum).toHaveAttribute('aria-pressed', 'false');
    fireEvent.click(ethereum);
    expect(ethereum).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(unichain);
    expect(unichain).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getAllByText(/Not deployed yet/).length).toBeGreaterThan(0);
    expect(screen.getByRole('button', { name: 'Connect wallet' })).toBeInTheDocument();
    expect(screen.getAllByText(/0xD519E52279248fa5D1e64B9201535C295fBB8040/i).length).toBeGreaterThan(0);
  });
});
