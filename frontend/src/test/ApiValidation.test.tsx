import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { App } from '../App';
import { DEMO, jsonResponse } from './fixtures';

function demoResponse(body: unknown): void {
  vi.stubGlobal('fetch', vi.fn<typeof fetch>().mockResolvedValue(jsonResponse(body)));
}

describe('successful response validation', () => {
  afterEach(() => {
    cleanup();
    vi.unstubAllGlobals();
  });

  it('rejects an unexpected demo success status instead of rendering it', async () => {
    const malformed = structuredClone(DEMO);
    malformed.initial_preview.status = 'UNEXPECTED_LIVE_STATUS';
    demoResponse(malformed);
    render(<App />);

    const alert = await screen.findByRole('alert');
    expect(alert).toHaveTextContent('Demo could not be loaded');
    expect(alert).toHaveTextContent('Invalid server response');
    expect(screen.queryByText('UNEXPECTED_LIVE_STATUS')).not.toBeInTheDocument();
  });

  it('rejects a malformed preview after a valid demo without replacing the last valid target', async () => {
    const fetchMock = vi.fn<typeof fetch>().mockImplementation((input) => {
      if (input === '/api/v1/demo') return Promise.resolve(jsonResponse(DEMO));
      if (input === '/api/v1/forecast/preview') return Promise.resolve(jsonResponse({ status: 'UNEXPECTED_LIVE_STATUS' }));
      return Promise.reject(new Error(`Unexpected request: ${String(input)}`));
    });
    vi.stubGlobal('fetch', fetchMock);
    render(<App />);
    expect(await screen.findByText('30%')).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: /apply deliberate alice example/i }));
    fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));

    const alert = await screen.findByRole('alert');
    expect(alert).toHaveTextContent('INVALID_RESPONSE');
    expect(alert).toHaveTextContent('Invalid server response');
    expect(screen.getByText('30%')).toBeInTheDocument();
    expect(screen.queryByText('UNEXPECTED_LIVE_STATUS')).not.toBeInTheDocument();
    expect(screen.queryByText('0%')).not.toBeInTheDocument();
    expect(fetchMock.mock.calls.filter(([url]) => url === '/api/v1/forecast/preview')).toHaveLength(1);
  });

  it('rejects a missing aggregate bin instead of substituting zero', async () => {
    const malformed = structuredClone(DEMO);
    malformed.initial_preview.aggregate_q.splice(2, 1);
    demoResponse(malformed);
    render(<App />);

    const alert = await screen.findByRole('alert');
    expect(alert).toHaveTextContent('Demo could not be loaded');
    expect(alert).toHaveTextContent('initial_preview.aggregate_q');
    expect(screen.queryByText('0%')).not.toBeInTheDocument();
  });

  it('rejects a successful preview whose WAD vector does not conserve one', async () => {
    const malformed = structuredClone(DEMO);
    malformed.initial_preview.aggregate_q_wad[0] = '1';
    demoResponse(malformed);
    render(<App />);

    const alert = await screen.findByRole('alert');
    expect(alert).toHaveTextContent('Demo could not be loaded');
    expect(alert).toHaveTextContent('initial_preview.aggregate_q_wad');
  });

  it('rejects non-synthetic evidence in a successful preview', async () => {
    const malformed = structuredClone(DEMO);
    malformed.initial_preview.evidence.source = 'LIVE_CHAIN';
    demoResponse(malformed);
    render(<App />);

    const alert = await screen.findByRole('alert');
    expect(alert).toHaveTextContent('Demo could not be loaded');
    expect(alert).toHaveTextContent('initial_preview.evidence.source');
    expect(screen.queryByText('LIVE_CHAIN')).not.toBeInTheDocument();
  });

  it('rejects an execution state that implies an allocation occurred', async () => {
    const malformed = structuredClone(DEMO);
    malformed.initial_preview.execution.allocation_status = 'EXECUTED';
    demoResponse(malformed);
    render(<App />);

    const alert = await screen.findByRole('alert');
    expect(alert).toHaveTextContent('Demo could not be loaded');
    expect(alert).toHaveTextContent('initial_preview.execution.allocation_status');
    expect(screen.queryByText('EXECUTED')).not.toBeInTheDocument();
  });

  it('renders valid exponent-form decimals without changing their exact table strings', async () => {
    const valid = structuredClone(DEMO);
    valid.initial_preview.aggregate_q[2] = '3e-1';
    demoResponse(valid);
    render(<App />);

    expect(await screen.findByText('30%')).toBeInTheDocument();
    expect(screen.getAllByText('3e-1', { exact: true })).toHaveLength(2);
    expect(screen.queryByText('3e-1%')).not.toBeInTheDocument();
  });
});
