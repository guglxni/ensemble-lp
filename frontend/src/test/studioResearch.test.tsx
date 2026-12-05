import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { ForecastProfile } from '../site/live/ForecastProfile';
import { ReplayLab } from '../site/research/ReplayLab';
import { ResearchSignals } from '../site/research/ResearchSignals';

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe('studio research interactions', () => {
  it('uses the local draft for both the contour and its accessible description', () => {
    const view = render(<ForecastProfile bins={['.1', '.1', '.6', '.1', '.1']} valid />);
    expect(screen.getByRole('img')).toHaveAccessibleName(/Centre .6/);
    view.rerender(<ForecastProfile bins={['.1', '.1', 'bad', '.1', '.1']} valid={false} />);
    expect(screen.getByText('Editing')).toBeVisible();
  });
  it('updates the score when the replay weights change', () => {
    render(<ReplayLab />);
    const value = screen.getByText('Log skill vs uniform').nextElementSibling!;
    const previous = value.textContent;
    fireEvent.change(screen.getByRole('slider'), { target: { value: 100 } });
    expect(screen.getByText('Alice 100%')).toBeVisible();
    expect(value.textContent).not.toBe(previous);
  });
  it('reads only on request and distinguishes a zero fee from a failed refresh', async () => {
    const fetch = vi
      .fn()
      .mockResolvedValueOnce(new Response(JSON.stringify([{ finalityThreshold: 2000, minimumFee: 0 }])))
      .mockRejectedValueOnce(new Error('offline'));
    vi.stubGlobal('fetch', fetch);
    render(
      <QueryClientProvider client={new QueryClient()}>
        <ResearchSignals />
      </QueryClientProvider>,
    );
    const card = within(screen.getByRole('heading', { name: 'USDC fee schedule' }).closest('article')!);
    expect(fetch).not.toHaveBeenCalled();
    fireEvent.click(card.getByText('Read source'));
    expect(await card.findByText('0 bps')).toBeVisible();
    fireEvent.click(card.getByText('Read again'));
    expect(await card.findByText('Provider read unavailable.')).toBeVisible();
    expect(card.queryByText('0 bps')).toBeNull();
  });
});
