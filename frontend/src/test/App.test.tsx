import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { App } from '../App';
import { validateForecasts } from '../components/ForecastEditor';
import { DEMO, jsonResponse } from './fixtures';

function installFetch(preview?: () => Promise<Response>) {
  const fetchMock = vi.fn<typeof fetch>();
  fetchMock.mockImplementation((input) => {
    if (input === '/api/v1/demo') return Promise.resolve(jsonResponse(DEMO));
    return preview ? preview() : Promise.resolve(jsonResponse(DEMO.changed_preview));
  });
  vi.stubGlobal('fetch', fetchMock);
  return fetchMock;
}

function reweightedPreview() {
  const response = structuredClone(DEMO.initial_preview);
  response.forecasts[0]!.weight = '0.60';
  response.forecasts[1]!.weight = '0.40';
  response.aggregate_q = ['0.10', '0.16', '0.32', '0.22', '0.20'];
  response.aggregate_q_wad = [
    '100000000000000000', '160000000000000000', '320000000000000000',
    '220000000000000000', '200000000000000000',
  ];
  return response;
}

describe('forecast studio', () => {
  afterEach(() => {
    cleanup();
    vi.unstubAllGlobals();
  });

  it('loads the canonical demo and shows the initial 30% target', async () => {
    const fetchMock = installFetch();
    render(<App />);
    expect(screen.getByText(/loading synthetic fixture/i)).toBeInTheDocument();
    expect(await screen.findByText('30%')).toBeInTheDocument();
    expect(screen.getAllByText('SYNTHETIC / LOCAL ONLY')).toHaveLength(1);
    expect(screen.getByRole('heading', { name: /Forecast the time\.\s*Inspect the liquidity\./ })).toBeInTheDocument();
    expect(screen.getByRole('navigation', { name: 'Workflow' })).toBeInTheDocument();
    for (const curator of ['alice', 'bob']) {
      expect(within(screen.getByRole('group', { name: `${curator} forecast` })).getByText('1.000000000000000000 · exact')).toBeInTheDocument();
    }
    expect(screen.getByText(/curator weight sum/i)).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith('/api/v1/demo', expect.objectContaining({ signal: expect.any(AbortSignal) }));
  });

  it('labels the hosted studio as a calculator and points at the live epoch', async () => {
    vi.stubEnv('VITE_HOSTED_DEMO', 'true');
    installFetch();
    render(<App />);
    await screen.findByText('30%');
    expect(screen.getAllByText('SYNTHETIC STUDIO')).toHaveLength(1);
    expect(screen.queryByText('SYNTHETIC DEMO (hosted)')).not.toBeInTheDocument();
    expect(screen.queryByText('SYNTHETIC / LOCAL ONLY')).not.toBeInTheDocument();
    expect(screen.getByText(/does not send a transaction/i)).toBeInTheDocument();
    vi.unstubAllEnvs();
  });

  it('edits Alice, submits the exact wire request, and renders the server 35% response', async () => {
    const fetchMock = installFetch();
    render(<App />);
    await screen.findByText('30%');
    fireEvent.click(screen.getByRole('button', { name: /apply deliberate alice example/i }));
    fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));
    expect(await screen.findByText('35%')).toBeInTheDocument();
    const previewCall = fetchMock.mock.calls.find(([input]) => input === '/api/v1/forecast/preview');
    expect(previewCall?.[1]).toMatchObject({
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ schema_version: 1, forecasts: [
        { curator_id: 'alice', q: ['0.10', '0.15', '0.50', '0.15', '0.10'], weight: '0.50' },
        { curator_id: 'bob', q: ['0.10', '0.10', '0.20', '0.25', '0.35'], weight: '0.50' },
      ] }),
    });
    expect(screen.getByRole('status')).toHaveTextContent('Synthetic target updated');
  });

  it('rejects invalid local input, identifies it, focuses it, and makes no preview call', async () => {
    const fetchMock = installFetch();
    render(<App />);
    await screen.findByText('30%');
    const input = screen.getByRole('textbox', { name: /alice.*far-below/i });
    fireEvent.change(input, { target: { value: '1e0' } });
    fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));
    expect(await screen.findByText(/plain decimal string/i)).toBeInTheDocument();
    expect(screen.getByText(/canonical plain decimals only; exponent notation is not accepted/i)).toBeInTheDocument();
    expect(input).toHaveAttribute('aria-invalid', 'true');
    expect(input).toHaveFocus();
    expect(fetchMock.mock.calls.some(([url]) => url === '/api/v1/forecast/preview')).toBe(false);
  });

  it('associates a vector-sum error only with the first Alice bin and focuses it', async () => {
    const fetchMock = installFetch();
    render(<App />);
    await screen.findByText('30%');
    const first = screen.getByRole('textbox', { name: /alice.*far-below/i });
    fireEvent.change(screen.getByRole('textbox', { name: /alice.*center/i }), { target: { value: '0.41' } });
    fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));

    const vectorErrors = await screen.findAllByText('The five values must sum exactly to 1.');
    expect(vectorErrors).toHaveLength(1);
    const vectorError = vectorErrors[0]!;
    expect(vectorError).toHaveAttribute('role', 'alert');
    expect(first).toHaveAttribute('aria-invalid', 'true');
    expect(first).toHaveAttribute('aria-describedby', vectorError.id);
    expect(first).toHaveFocus();
    for (const label of ['Below', 'Center', 'Above', 'Far-above']) {
      const input = screen.getByRole('textbox', { name: `alice ${label} target occupancy probability mass` });
      expect(input).not.toHaveAttribute('aria-invalid', 'true');
      expect(input).not.toHaveAttribute('aria-describedby');
    }
    expect(fetchMock.mock.calls.filter(([url]) => url === '/api/v1/forecast/preview')).toHaveLength(0);
  });

  it('keeps the last good aggregate visible after a server error', async () => {
    const fetchMock = installFetch(() => Promise.resolve(jsonResponse({ error: { code: 'INVALID_FORECAST', message: 'A probability vector must sum exactly to one.', fields: ['forecasts.0.q'] } }, 400)));
    render(<App />);
    await screen.findByText('30%');
    fireEvent.click(screen.getByRole('button', { name: /apply deliberate alice example/i }));
    fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));
    expect(await screen.findByText(/INVALID_FORECAST/)).toBeInTheDocument();
    expect(screen.getByText('30%')).toBeInTheDocument();
    expect(screen.getByText(/forecasts\.0\.q/)).toBeInTheDocument();
  });

  it('offers retry after initial network failure and never substitutes fixture data', async () => {
    const fetchMock = vi.fn<typeof fetch>().mockRejectedValueOnce(new Error('offline')).mockResolvedValueOnce(jsonResponse(DEMO));
    vi.stubGlobal('fetch', fetchMock);
    render(<App />);
    expect(await screen.findByRole('button', { name: /retry loading demo/i })).toBeInTheDocument();
    expect(screen.queryByText('30%')).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /retry loading demo/i }));
    expect(await screen.findByText('30%')).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });

  it('marks the previous result stale while edited values have not been submitted', async () => {
    installFetch();
    render(<App />);
    await screen.findByText('30%');
    fireEvent.change(screen.getByRole('textbox', { name: /alice.*center/i }), { target: { value: '0.41' } });
    expect(screen.getByText(/STALE — preview not rerun/)).toBeInTheDocument();
    expect(screen.getByText('30%')).toBeInTheDocument();
  });

  it('states execution, observation and economics are unavailable and provides exact target table', async () => {
    installFetch();
    render(<App />);
    await screen.findByText('30%');
    expect(screen.getAllByText('NOT_ATTEMPTED')).toHaveLength(2);
    expect(screen.getByText('No transaction')).toBeInTheDocument();
    expect(screen.getByText('NOT_STARTED')).toBeInTheDocument();
    expect(screen.getAllByText('UNAVAILABLE')).toHaveLength(4);
    expect(screen.getByText(/no actual position records/i)).toBeInTheDocument();
    expect(screen.getByText(/no actual liquidity records/i)).toBeInTheDocument();
    for (const curator of ['alice', 'bob']) {
      expect(within(screen.getByRole('group', { name: `${curator} forecast` })).getByText('1.000000000000000000 · exact')).toBeInTheDocument();
    }
    const table = screen.getByRole('table', { name: /exact target occupancy probability mass/i });
    expect(within(table).getAllByRole('row')).toHaveLength(6);
    expect(within(table).getByRole('row', { name: /Center.*0\.30/ })).toBeInTheDocument();
    expect(screen.queryByText(/APY|profit|TVL|token liquidity/i)).not.toBeInTheDocument();
    expect(screen.getByRole('img', { name: /distribution comparison/i })).toBeInTheDocument();
  });

  it('shows a retry action for preview network failure while retaining the target', async () => {
    const fetchMock = installFetch(() => Promise.reject(new Error('offline')));
    render(<App />);
    await screen.findByText('30%');
    fireEvent.click(screen.getByRole('button', { name: /apply deliberate alice example/i }));
    fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));
    expect(await screen.findByRole('button', { name: /retry preview/i })).toBeInTheDocument();
    expect(screen.getByText('30%')).toBeInTheDocument();
    expect(fetchMock.mock.calls.filter(([url]) => url === '/api/v1/forecast/preview')).toHaveLength(1);
  });

  it('clears local edits without suggesting on-chain deletion', async () => {
    installFetch();
    render(<App />);
    await screen.findByText('30%');
    fireEvent.click(screen.getByRole('button', { name: /apply deliberate alice example/i }));
    fireEvent.click(screen.getByRole('button', { name: /clear local edits/i }));
    expect(screen.getByRole('textbox', { name: /alice.*center/i })).toHaveValue('0.40');
    expect(screen.getByText(/local edits restored to demo values/i)).toBeInTheDocument();
  });

  it('assigns an Alice-caused roster-sum error to Alice and focuses her weight', async () => {
    const fetchMock = installFetch();
    render(<App />);
    await screen.findByText('30%');
    const aliceWeight = screen.getByRole('textbox', { name: /alice curator weight/i });
    const bobWeight = screen.getByRole('textbox', { name: /bob curator weight/i });
    fireEvent.change(aliceWeight, { target: { value: '0.49' } });
    fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));

    const weightErrors = await screen.findAllByText('Curator weights must sum exactly to 1.');
    expect(weightErrors).toHaveLength(1);
    expect(weightErrors[0]).toHaveAttribute('role', 'alert');
    expect(bobWeight).not.toHaveAttribute('aria-invalid', 'true');
    expect(bobWeight).not.toHaveAttribute('aria-describedby');
    expect(aliceWeight).toHaveAttribute('aria-invalid', 'true');
    expect(aliceWeight).toHaveAttribute('aria-describedby', weightErrors[0]!.id);
    expect(aliceWeight).toHaveFocus();
    expect(fetchMock.mock.calls.filter(([url]) => url === '/api/v1/forecast/preview')).toHaveLength(0);
  });

  it('selects the first dirty weight when both curators caused the roster-sum error', async () => {
    const fetchMock = installFetch();
    render(<App />);
    await screen.findByText('30%');
    const aliceWeight = screen.getByRole('textbox', { name: /alice curator weight/i });
    const bobWeight = screen.getByRole('textbox', { name: /bob curator weight/i });
    fireEvent.change(aliceWeight, { target: { value: '0.49' } });
    fireEvent.change(bobWeight, { target: { value: '0.49' } });
    fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));

    expect(await screen.findAllByText('Curator weights must sum exactly to 1.')).toHaveLength(1);
    expect(aliceWeight).toHaveAttribute('aria-invalid', 'true');
    expect(aliceWeight).toHaveFocus();
    expect(bobWeight).not.toHaveAttribute('aria-invalid', 'true');
    expect(fetchMock.mock.calls.filter(([url]) => url === '/api/v1/forecast/preview')).toHaveLength(0);
  });

  it('uses a deterministic first-row fallback when no roster baseline is supplied', () => {
    const values = structuredClone(DEMO.initial_preview.forecasts);
    values[0]!.weight = '0.49';
    expect(validateForecasts(values)).toEqual({
      'forecasts.0.weight': 'Curator weights must sum exactly to 1.',
    });
  });

  it('compares roster weights with the last successful preview rather than fixture initials', async () => {
    const fetchMock = installFetch(() => Promise.resolve(jsonResponse(reweightedPreview())));
    render(<App />);
    await screen.findByText('30%');
    fireEvent.change(screen.getByRole('textbox', { name: /alice curator weight/i }), { target: { value: '0.60' } });
    fireEvent.change(screen.getByRole('textbox', { name: /bob curator weight/i }), { target: { value: '0.40' } });
    fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));
    await waitFor(() => expect(screen.getByRole('status')).toHaveTextContent('Synthetic target updated'));
    expect(screen.getByText('32%')).toBeInTheDocument();

    const aliceWeight = screen.getByRole('textbox', { name: /alice curator weight/i });
    const bobWeight = screen.getByRole('textbox', { name: /bob curator weight/i });
    fireEvent.change(aliceWeight, { target: { value: '0.50' } });
    fireEvent.change(bobWeight, { target: { value: '0.49' } });
    fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));

    expect(await screen.findAllByText('Curator weights must sum exactly to 1.')).toHaveLength(1);
    expect(aliceWeight).toHaveAttribute('aria-invalid', 'true');
    expect(aliceWeight).toHaveFocus();
    expect(bobWeight).not.toHaveAttribute('aria-invalid', 'true');
    expect(fetchMock.mock.calls.filter(([url]) => url === '/api/v1/forecast/preview')).toHaveLength(1);
  });

  it('retains the last successful roster baseline after a server error', async () => {
    let previewCount = 0;
    const fetchMock = installFetch(() => {
      previewCount += 1;
      if (previewCount === 1) return Promise.resolve(jsonResponse(reweightedPreview()));
      return Promise.resolve(jsonResponse({ error: { code: 'INVALID_FORECAST', message: 'Rejected preview.', fields: ['forecasts.0.q'] } }, 400));
    });
    render(<App />);
    await screen.findByText('30%');
    fireEvent.change(screen.getByRole('textbox', { name: /alice curator weight/i }), { target: { value: '0.60' } });
    fireEvent.change(screen.getByRole('textbox', { name: /bob curator weight/i }), { target: { value: '0.40' } });
    fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));
    expect(await screen.findByText('32%')).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: /apply deliberate alice example/i }));
    fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));
    expect(await screen.findByText(/INVALID_FORECAST/)).toBeInTheDocument();
    expect(screen.getByText('32%')).toBeInTheDocument();

    const aliceWeight = screen.getByRole('textbox', { name: /alice curator weight/i });
    const bobWeight = screen.getByRole('textbox', { name: /bob curator weight/i });
    fireEvent.change(aliceWeight, { target: { value: '0.50' } });
    fireEvent.change(bobWeight, { target: { value: '0.49' } });
    fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));

    expect(await screen.findAllByText('Curator weights must sum exactly to 1.')).toHaveLength(1);
    expect(aliceWeight).toHaveAttribute('aria-invalid', 'true');
    expect(aliceWeight).toHaveFocus();
    expect(bobWeight).not.toHaveAttribute('aria-invalid', 'true');
    expect(fetchMock.mock.calls.filter(([url]) => url === '/api/v1/forecast/preview')).toHaveLength(2);
  });

  it('focuses the curator weight field when the exact roster sum is wrong', async () => {
    const fetchMock = installFetch();
    render(<App />);
    await screen.findByText('30%');
    const weight = screen.getByRole('textbox', { name: /bob curator weight/i });
    fireEvent.change(weight, { target: { value: '0.49' } });
    fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));
    const weightErrors = await screen.findAllByText(/curator weights must sum exactly to 1/i);
    expect(weightErrors).toHaveLength(1);
    expect(weightErrors[0]).toHaveAttribute('role', 'alert');
    expect(weight).toHaveAttribute('aria-describedby', weightErrors[0]!.id);
    expect(screen.getByRole('textbox', { name: /alice curator weight/i })).not.toHaveAttribute('aria-invalid', 'true');
    expect(weight).toHaveAttribute('aria-invalid', 'true');
    expect(weight).toHaveFocus();
    expect(fetchMock.mock.calls.some(([url]) => url === '/api/v1/forecast/preview')).toBe(false);
  });

  it('rejects a sub-minimum bin value even when the vector sums exactly', async () => {
    const fetchMock = installFetch();
    render(<App />);
    await screen.findByText('30%');
    const first = screen.getByRole('textbox', { name: /alice.*far-below/i });
    fireEvent.change(first, { target: { value: '0.0000001' } });
    const below = screen.getByRole('textbox', { name: 'alice Below target occupancy probability mass' });
    fireEvent.change(below, { target: { value: '0.2999999' } });
    fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));
    expect(await screen.findByText(/at least 0\.000001/i)).toBeInTheDocument();
    expect(first).toHaveAttribute('aria-invalid', 'true');
    expect(first).toHaveFocus();
    expect(fetchMock.mock.calls.some(([url]) => url === '/api/v1/forecast/preview')).toBe(false);
  });

  it('aborts demo load on unmount', async () => {
    let receivedSignal: AbortSignal | undefined;
    const fetchMock = vi.fn<typeof fetch>().mockImplementation((_input, init) => {
      receivedSignal = init?.signal ?? undefined;
      return new Promise(() => undefined);
    });
    vi.stubGlobal('fetch', fetchMock);
    const { unmount } = render(<App />);
    await waitFor(() => expect(fetchMock).toHaveBeenCalledOnce());
    unmount();
    expect(receivedSignal?.aborted).toBe(true);
  });
});
