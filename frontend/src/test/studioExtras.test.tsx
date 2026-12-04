import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { App } from '../App';
import { DEMO, jsonResponse } from './fixtures';

const RECOMPUTED = { ...structuredClone(DEMO.calibration), updated_weights: ['0.6', '0.4'], updated_weights_wad: ['600000000000000000', '400000000000000000'] };

function changedPreview() {
  const response = structuredClone(DEMO.changed_preview);
  response.forecasts = [{ ...response.forecasts[0]!, q: [...DEMO.fixture.q_A_deliberate_change] }, response.forecasts[1]!];
  return response;
}

function installFetch(calibration: () => Promise<Response> = () => Promise.resolve(jsonResponse(RECOMPUTED))) {
  const fetchMock = vi.fn<typeof fetch>();
  fetchMock.mockImplementation((input) => {
    if (input === '/api/v1/demo') return Promise.resolve(jsonResponse(DEMO));
    if (input === '/api/v1/calibration/preview') return calibration();
    return Promise.resolve(jsonResponse(changedPreview()));
  });
  vi.stubGlobal('fetch', fetchMock);
  return fetchMock;
}

describe('studio calibration, receipt and hosted wording', () => {
  afterEach(() => {
    cleanup();
    vi.unstubAllGlobals();
    vi.unstubAllEnvs();
  });

  it('shows the server calibration from the demo with its caveat and exact strings', async () => {
    installFetch();
    render(<App />);
    await screen.findByText('30%');
    const panel = screen.getByRole('region', { name: 'Score against a declared example outcome' });
    expect(within(panel).getByText('Relative log score measures forecast calibration, not LP return.')).toBeInTheDocument();
    const table = within(panel).getByRole('table', { name: /Relative log scores/ });
    expect(within(table).getByText(DEMO.calibration.scores_relative_nats[0]!)).toBeInTheDocument();
    expect(within(panel).getByText(/GET \/api\/v1\/demo/)).toBeInTheDocument();
    expect(within(panel).getByText(/not a protocol observation or tick-time receipt/)).toBeInTheDocument();
    expect(within(panel).queryByText(/APY|profit|yield/i)).not.toBeInTheDocument();
  });

  it('recomputes calibration on request with the exact wire body for the last successful preview', async () => {
    const fetchMock = installFetch();
    render(<App />);
    await screen.findByText('30%');
    fireEvent.click(screen.getByRole('button', { name: 'Recompute calibration for current inputs' }));
    await waitFor(() => expect(screen.getByRole('status')).toHaveTextContent('Synthetic calibration updated'));
    const call = fetchMock.mock.calls.find(([url]) => url === '/api/v1/calibration/preview');
    expect(JSON.parse(String(call?.[1]?.body))).toEqual({
      schema_version: 1,
      predictions: DEMO.initial_preview.forecasts.map(({ curator_id, q }) => ({ curator_id, q })),
      observed: DEMO.fixture.observed_outcome_for_math_example,
      reference: DEMO.fixture.uniform_reference,
      prior_weights: ['0.50', '0.50'],
      eta: '0.2',
      tau: '0.01',
      loss_cap: '2',
    });
    expect(screen.getByText('0.6')).toBeInTheDocument();
    expect(screen.getByText(/POST \/api\/v1\/calibration\/preview/)).toBeInTheDocument();
  });

  it('never calls the calibration endpoint without an explicit action', async () => {
    const fetchMock = installFetch();
    render(<App />);
    await screen.findByText('30%');
    expect(fetchMock.mock.calls.some(([url]) => url === '/api/v1/calibration/preview')).toBe(false);
  });

  it('marks calibration as computed for earlier inputs after a new preview', async () => {
    installFetch();
    render(<App />);
    await screen.findByText('30%');
    fireEvent.click(screen.getByRole('button', { name: /apply deliberate alice example/i }));
    fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));
    await screen.findByText('35%');
    expect(screen.getByText('EARLIER INPUTS')).toBeInTheDocument();
    expect(screen.getByText(/The forecasts changed since this calibration was computed/)).toBeInTheDocument();
  });

  it('keeps the previous calibration and reports a server calibration error', async () => {
    installFetch(() => Promise.resolve(jsonResponse({ error: { code: 'CALIBRATION_ROUNDING_FAILURE', message: 'rounded roster weight vanished; epoch requires failure', fields: ['request'] } }, 400)));
    render(<App />);
    await screen.findByText('30%');
    fireEvent.click(screen.getByRole('button', { name: 'Recompute calibration for current inputs' }));
    expect(await screen.findByText(/CALIBRATION_ROUNDING_FAILURE: rounded roster weight vanished/)).toHaveAttribute('role', 'alert');
    expect(screen.getByText(DEMO.calibration.scores_relative_nats[0]!)).toBeInTheDocument();
  });

  it('copies the exact server digest and reports clipboard denial honestly', async () => {
    installFetch();
    const writeText = vi.fn<(text: string) => Promise<void>>().mockResolvedValueOnce(undefined).mockRejectedValueOnce(new Error('denied'));
    vi.stubGlobal('navigator', { ...navigator, clipboard: { writeText } });
    render(<App />);
    await screen.findByText('30%');
    fireEvent.click(screen.getByRole('button', { name: 'Copy digest' }));
    expect(await screen.findByText('Preview digest copied.')).toBeInTheDocument();
    expect(writeText).toHaveBeenCalledWith(DEMO.initial_preview.evidence.preview_digest);
    fireEvent.click(screen.getByRole('button', { name: 'Copy digest' }));
    expect(await screen.findByText(/Clipboard access was denied/)).toBeInTheDocument();
  });

  it('downloads the exact last response as a synthetic receipt', async () => {
    installFetch();
    const blobs: Blob[] = [];
    const create = vi.fn((blob: Blob) => { blobs.push(blob); return 'blob:receipt'; });
    const revoke = vi.fn();
    vi.stubGlobal('URL', Object.assign(Object.create(URL), { createObjectURL: create, revokeObjectURL: revoke }));
    const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => undefined);
    render(<App />);
    await screen.findByText('30%');
    fireEvent.click(screen.getByRole('button', { name: 'Download synthetic receipt' }));
    expect(click).toHaveBeenCalledOnce();
    expect(revoke).toHaveBeenCalledWith('blob:receipt');
    const body = JSON.parse(await blobs[0]!.text()) as { evidence: { not_chain_commitment: boolean; preview_digest: string } };
    expect(body.evidence).toMatchObject({ not_chain_commitment: true, preview_digest: DEMO.initial_preview.evidence.preview_digest });
    expect(screen.getByText(/Synthetic receipt downloaded/)).toBeInTheDocument();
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
    expect(screen.getByText('HOSTED DEMO')).toBeInTheDocument();
  });

  it('draws each curator shape from the entered values and explains when it cannot', async () => {
    installFetch();
    render(<App />);
    await screen.findByText('30%');
    expect(screen.getByRole('img', { name: 'alice forecast shape as entered: 0.10, 0.20, 0.40, 0.20, 0.10' })).toBeInTheDocument();
    fireEvent.change(screen.getByRole('textbox', { name: /alice.*center/i }), { target: { value: '4e-1' } });
    expect(screen.getByText('Shape appears when all five values are plain decimals.')).toBeInTheDocument();
  });
});
