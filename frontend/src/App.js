import { Fragment as _Fragment, jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useCallback, useEffect, useRef, useState } from 'react';
import { ApiError, getDemo, previewForecast } from './api/client';
import { AppShell } from './components/AppShell';
import { DistributionChart } from './components/DistributionChart';
import { ExecutionPanel } from './components/ExecutionPanel';
import { ForecastEditor, toRequest, validateForecasts } from './components/ForecastEditor';
import { Notice } from './components/Notice';
function initialValues(demo) {
    return demo.initial_preview.forecasts.map((row) => ({ curator_id: row.curator_id, q: [...row.q], weight: row.weight }));
}
function percent(value) {
    if (!/^(?:0|[1-9]\d*)(?:\.\d{1,18})?$/.test(value))
        return `${value}%`;
    const [whole = '0', fraction = ''] = value.split('.');
    const scaled = BigInt(whole) * 100n + BigInt((fraction + '00').slice(0, 2));
    const tail = fraction.slice(2).replace(/0+$/, '');
    return tail ? `${scaled}.${tail}%` : `${scaled}%`;
}
function requestKey(request) { return JSON.stringify(request); }
function messageOf(reason) { return reason instanceof Error ? reason.message : 'The request could not be completed.'; }
export function App() {
    const [loadAttempt, setLoadAttempt] = useState(0);
    const [demo, setDemo] = useState(null);
    const [loadError, setLoadError] = useState(null);
    const [values, setValues] = useState(null);
    const [current, setCurrent] = useState(null);
    const [submittedKey, setSubmittedKey] = useState(null);
    const [errors, setErrors] = useState({});
    const [pending, setPending] = useState(false);
    const [previewError, setPreviewError] = useState(null);
    const [announcement, setAnnouncement] = useState('');
    const [notice, setNotice] = useState('');
    const requestId = useRef(0);
    const previewController = useRef(null);
    useEffect(() => {
        const controller = new AbortController();
        setLoadError(null);
        void getDemo(controller.signal).then((result) => {
            if (controller.signal.aborted)
                return;
            setDemo(result);
            setCurrent(result.initial_preview);
            const initial = initialValues(result);
            setValues(initial);
            setSubmittedKey(requestKey(toRequest(initial)));
        }).catch((reason) => { if (!controller.signal.aborted)
            setLoadError(messageOf(reason)); });
        return () => controller.abort();
    }, [loadAttempt]);
    useEffect(() => () => { previewController.current?.abort(); requestId.current += 1; }, []);
    const retryLoad = useCallback(() => {
        setDemo(null);
        setValues(null);
        setCurrent(null);
        setLoadError(null);
        setLoadAttempt((attempt) => attempt + 1);
    }, []);
    const updateValues = useCallback((next) => {
        setValues(next);
        setErrors({});
        setPreviewError(null);
        setAnnouncement('');
    }, []);
    const submit = useCallback(async () => {
        if (!values || pending)
            return;
        const localErrors = validateForecasts(values);
        setErrors(localErrors);
        setPreviewError(null);
        if (Object.keys(localErrors).length)
            return;
        const request = toRequest(values);
        const id = ++requestId.current;
        previewController.current?.abort();
        const controller = new AbortController();
        previewController.current = controller;
        setPending(true);
        setAnnouncement('');
        try {
            const response = await previewForecast(request, controller.signal);
            if (controller.signal.aborted || id !== requestId.current)
                return;
            setCurrent(response);
            setSubmittedKey(requestKey(request));
            setErrors({});
            setPreviewError(null);
            setAnnouncement('Synthetic target updated');
        }
        catch (reason) {
            if (controller.signal.aborted || id !== requestId.current)
                return;
            if (reason instanceof ApiError)
                setPreviewError({ message: reason.message, code: reason.code, fields: reason.fields });
            else
                setPreviewError({ message: messageOf(reason), fields: [] });
        }
        finally {
            if (id === requestId.current)
                setPending(false);
        }
    }, [pending, values]);
    if (!demo || !values || !current) {
        return _jsx(AppShell, { children: _jsx("section", { className: "load-state", "aria-live": "polite", children: loadError ? _jsxs(_Fragment, { children: [_jsx(Notice, { tone: "danger", title: "Demo could not be loaded", children: loadError }), _jsx("button", { className: "button button-primary", onClick: retryLoad, children: "Retry loading demo" })] }) : _jsx("p", { children: "Loading synthetic fixture" }) }) });
    }
    const liveRequest = toRequest(values);
    const stale = requestKey(liveRequest) !== submittedKey;
    const changedCenter = current.aggregate_q[2] ?? '0';
    const initialCenter = demo.initial_preview.aggregate_q[2] ?? '0';
    const fieldList = previewError?.fields.length ? _jsxs("p", { className: "error-fields", children: ["Fields: ", previewError.fields.join(', ')] }) : null;
    return _jsxs(AppShell, { children: [_jsxs("div", { className: "page-intro", children: [_jsxs("div", { children: [_jsx("span", { className: "eyebrow", children: "FORECAST STUDIO / LOCAL SYNTHETIC SLICE" }), _jsxs("h1", { children: ["Forecast the time.", _jsx("br", {}), _jsx("span", { children: "Inspect the liquidity." })] })] }), _jsx("p", { children: "Curator distributions \u2192 weighted target. The calculation is local and inspectable; execution and economic outcomes are not connected." })] }), notice ? _jsx(Notice, { children: notice }) : null, _jsxs("div", { className: "workspace", children: [_jsxs("div", { className: "workspace-input", children: [_jsx(ForecastEditor, { fixture: demo.fixture, values: values, errors: errors, pending: pending, onChange: updateValues, onSubmit: () => { void submit(); }, onRetry: () => { void submit(); }, onExample: () => {
                                    const next = values.map((row) => row.curator_id === 'alice' ? { ...row, q: [...demo.fixture.q_A_deliberate_change] } : row);
                                    updateValues(next);
                                    setNotice('Deliberate Alice example applied locally. Compute synthetic target to update the server result.');
                                }, onRestore: () => {
                                    const next = initialValues(demo);
                                    updateValues(next);
                                    setNotice('Initial demo values restored locally. No chain state was changed.');
                                }, onClear: () => {
                                    const next = initialValues(demo);
                                    updateValues(next);
                                    setNotice('Local edits restored to demo values. No on-chain data is deleted or changed.');
                                } }), previewError ? _jsxs(Notice, { tone: "danger", title: previewError.code ? `${previewError.code} · Preview not updated` : 'Preview request failed', children: [previewError.message, fieldList, _jsx("p", { children: "Last successful target remains visible. Correct the input or retry the preview when the local API is available." })] }) : null, _jsx(ExecutionPanel, { execution: current.execution })] }), _jsxs("div", { className: "workspace-results", children: [stale ? _jsx(Notice, { title: "STALE \u2014 preview not rerun", children: "Inputs changed \u2014 preview not rerun. The displayed aggregate is the last successful server response." }) : null, _jsxs("div", { className: "result-status", children: [_jsxs("div", { children: [_jsx("span", { className: "eyebrow", children: "SERVER RESULT" }), _jsx("strong", { children: current.status })] }), _jsxs("span", { className: "mono", children: ["centre ", percent(changedCenter), " \u00B7 initial ", percent(initialCenter)] })] }), _jsx("div", { role: "status", "aria-live": "polite", className: "sr-only", children: announcement }), _jsx(DistributionChart, { initial: demo.initial_preview, current: current, stale: stale }), _jsxs("details", { className: "panel receipt-panel", children: [_jsx("summary", { children: "Inspect exact synthetic response" }), _jsx("p", { children: "Server digest is preserved exactly. It is not a chain commitment." }), _jsx("code", { className: "digest", children: current.evidence.preview_digest }), _jsx("pre", { children: JSON.stringify(current, null, 2) })] })] })] })] });
}
