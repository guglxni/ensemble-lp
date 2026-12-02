import { jsx as _jsx } from "react/jsx-runtime";
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { App } from '../App';
import { DEMO, jsonResponse } from './fixtures';
function installFetch(preview) {
    const fetchMock = vi.fn();
    fetchMock.mockImplementation((input) => {
        if (input === '/api/v1/demo')
            return Promise.resolve(jsonResponse(DEMO));
        return preview ? preview() : Promise.resolve(jsonResponse(DEMO.changed_preview));
    });
    vi.stubGlobal('fetch', fetchMock);
    return fetchMock;
}
describe('forecast studio', () => {
    afterEach(() => {
        cleanup();
        vi.unstubAllGlobals();
    });
    it('loads the canonical demo and shows the initial 30% target', async () => {
        const fetchMock = installFetch();
        render(_jsx(App, {}));
        expect(screen.getByText(/loading synthetic fixture/i)).toBeInTheDocument();
        expect(await screen.findByText('30%')).toBeInTheDocument();
        expect(screen.getAllByText('0.500000000000000000 · exact')).toHaveLength(2);
        expect(screen.getByText(/curator weight sum/i)).toBeInTheDocument();
        expect(fetchMock).toHaveBeenCalledWith('/api/v1/demo', expect.objectContaining({ signal: expect.any(AbortSignal) }));
    });
    it('edits Alice, submits the exact wire request, and renders the server 35% response', async () => {
        const fetchMock = installFetch();
        render(_jsx(App, {}));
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
        render(_jsx(App, {}));
        await screen.findByText('30%');
        const input = screen.getByRole('textbox', { name: /alice.*far-below/i });
        fireEvent.change(input, { target: { value: '1e0' } });
        fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));
        expect(await screen.findByText(/plain decimal string/i)).toBeInTheDocument();
        expect(input).toHaveAttribute('aria-invalid', 'true');
        expect(input).toHaveFocus();
        expect(fetchMock.mock.calls.some(([url]) => url === '/api/v1/forecast/preview')).toBe(false);
    });
    it('keeps the last good aggregate visible after a server error', async () => {
        const fetchMock = installFetch(() => Promise.resolve(jsonResponse({ error: { code: 'INVALID_FORECAST', message: 'A probability vector must sum exactly to one.', fields: ['forecasts.0.q'] } }, 400)));
        render(_jsx(App, {}));
        await screen.findByText('30%');
        fireEvent.click(screen.getByRole('button', { name: /apply deliberate alice example/i }));
        fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));
        expect(await screen.findByText(/INVALID_FORECAST/)).toBeInTheDocument();
        expect(screen.getByText('30%')).toBeInTheDocument();
        expect(screen.getByText(/forecasts\.0\.q/)).toBeInTheDocument();
    });
    it('offers retry after initial network failure and never substitutes fixture data', async () => {
        const fetchMock = vi.fn().mockRejectedValueOnce(new Error('offline')).mockResolvedValueOnce(jsonResponse(DEMO));
        vi.stubGlobal('fetch', fetchMock);
        render(_jsx(App, {}));
        expect(await screen.findByRole('button', { name: /retry loading demo/i })).toBeInTheDocument();
        expect(screen.queryByText('30%')).not.toBeInTheDocument();
        fireEvent.click(screen.getByRole('button', { name: /retry loading demo/i }));
        expect(await screen.findByText('30%')).toBeInTheDocument();
        expect(fetchMock).toHaveBeenCalledTimes(2);
    });
    it('marks the previous result stale while edited values have not been submitted', async () => {
        installFetch();
        render(_jsx(App, {}));
        await screen.findByText('30%');
        fireEvent.change(screen.getByRole('textbox', { name: /alice.*center/i }), { target: { value: '0.41' } });
        expect(screen.getByText(/STALE — preview not rerun/)).toBeInTheDocument();
        expect(screen.getByText('30%')).toBeInTheDocument();
    });
    it('states execution, observation and economics are unavailable and provides exact target table', async () => {
        installFetch();
        render(_jsx(App, {}));
        await screen.findByText('30%');
        expect(screen.getAllByText('NOT_ATTEMPTED')).toHaveLength(2);
        expect(screen.getByText('No transaction')).toBeInTheDocument();
        expect(screen.getByText('NOT_STARTED')).toBeInTheDocument();
        expect(screen.getAllByText('UNAVAILABLE')).toHaveLength(4);
        expect(screen.getByText(/no actual position records/i)).toBeInTheDocument();
        expect(screen.getByText(/no actual liquidity records/i)).toBeInTheDocument();
        expect(screen.getAllByText('0.500000000000000000 · exact')).toHaveLength(2);
        const table = screen.getByRole('table', { name: /exact target occupancy probability mass/i });
        expect(within(table).getAllByRole('row')).toHaveLength(6);
        expect(within(table).getByRole('row', { name: /Center.*0\.30/ })).toBeInTheDocument();
        expect(screen.queryByText(/APY|profit|TVL|token liquidity/i)).not.toBeInTheDocument();
        expect(screen.getByRole('img', { name: /distribution comparison/i })).toBeInTheDocument();
    });
    it('shows a retry action for preview network failure while retaining the target', async () => {
        const fetchMock = installFetch(() => Promise.reject(new Error('offline')));
        render(_jsx(App, {}));
        await screen.findByText('30%');
        fireEvent.click(screen.getByRole('button', { name: /apply deliberate alice example/i }));
        fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));
        expect(await screen.findByRole('button', { name: /retry preview/i })).toBeInTheDocument();
        expect(screen.getByText('30%')).toBeInTheDocument();
        expect(fetchMock.mock.calls.filter(([url]) => url === '/api/v1/forecast/preview')).toHaveLength(1);
    });
    it('clears local edits without suggesting on-chain deletion', async () => {
        installFetch();
        render(_jsx(App, {}));
        await screen.findByText('30%');
        fireEvent.click(screen.getByRole('button', { name: /apply deliberate alice example/i }));
        fireEvent.click(screen.getByRole('button', { name: /clear local edits/i }));
        expect(screen.getByRole('textbox', { name: /alice.*center/i })).toHaveValue('0.40');
        expect(screen.getByText(/local edits restored to demo values/i)).toBeInTheDocument();
    });
    it('focuses the curator weight field when the exact roster sum is wrong', async () => {
        const fetchMock = installFetch();
        render(_jsx(App, {}));
        await screen.findByText('30%');
        const weight = screen.getByRole('textbox', { name: /bob curator weight/i });
        fireEvent.change(weight, { target: { value: '0.49' } });
        fireEvent.click(screen.getByRole('button', { name: 'Compute synthetic target' }));
        expect(await screen.findByText(/weights must sum exactly to 1/i)).toBeInTheDocument();
        expect(weight).toHaveAttribute('aria-invalid', 'true');
        expect(weight).toHaveFocus();
        expect(fetchMock.mock.calls.some(([url]) => url === '/api/v1/forecast/preview')).toBe(false);
    });
    it('rejects a sub-minimum bin value even when the vector sums exactly', async () => {
        const fetchMock = installFetch();
        render(_jsx(App, {}));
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
        let receivedSignal;
        const fetchMock = vi.fn().mockImplementation((_input, init) => {
            receivedSignal = init?.signal ?? undefined;
            return new Promise(() => undefined);
        });
        vi.stubGlobal('fetch', fetchMock);
        const { unmount } = render(_jsx(App, {}));
        await waitFor(() => expect(fetchMock).toHaveBeenCalledOnce());
        unmount();
        expect(receivedSignal?.aborted).toBe(true);
    });
});
