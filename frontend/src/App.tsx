import { useCallback, useEffect, useRef, useState } from 'react';
import { ApiError, getDemo, previewForecast } from './api/client';
import { AppShell } from './components/AppShell';
import { DistributionChart } from './components/DistributionChart';
import { ExecutionPanel } from './components/ExecutionPanel';
import { ForecastEditor, toRequest, validateForecasts, type EditorValues, type FieldErrors } from './components/ForecastEditor';
import { Notice } from './components/Notice';
import { formatPercent } from './lib/decimal';
import type { DemoResponse, ForecastPreviewRequest, ForecastPreviewResponse } from './types/api';

function initialValues(demo: DemoResponse): EditorValues {
  return demo.initial_preview.forecasts.map((row) => ({ curator_id: row.curator_id, q: [...row.q], weight: row.weight }));
}
function requestKey(request: ForecastPreviewRequest): string { return JSON.stringify(request); }
function messageOf(reason: unknown): string { return reason instanceof Error ? reason.message : 'The request could not be completed.'; }

export function App() {
  const [loadAttempt, setLoadAttempt] = useState(0);
  const [demo, setDemo] = useState<DemoResponse | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [values, setValues] = useState<EditorValues | null>(null);
  const [current, setCurrent] = useState<ForecastPreviewResponse | null>(null);
  const [submittedKey, setSubmittedKey] = useState<string | null>(null);
  const [errors, setErrors] = useState<FieldErrors>({});
  const [pending, setPending] = useState(false);
  const [previewError, setPreviewError] = useState<{ message: string; code?: string; fields: string[] } | null>(null);
  const [announcement, setAnnouncement] = useState('');
  const [notice, setNotice] = useState('');
  const requestId = useRef(0);
  const previewController = useRef<AbortController | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    setLoadError(null);
    void getDemo(controller.signal).then((result) => {
      if (controller.signal.aborted) return;
      setDemo(result);
      setCurrent(result.initial_preview);
      const initial = initialValues(result);
      setValues(initial);
      setSubmittedKey(requestKey(toRequest(initial)));
    }).catch((reason: unknown) => { if (!controller.signal.aborted) setLoadError(messageOf(reason)); });
    return () => controller.abort();
  }, [loadAttempt]);

  useEffect(() => () => { previewController.current?.abort(); requestId.current += 1; }, []);
  const retryLoad = useCallback(() => {
    setDemo(null); setValues(null); setCurrent(null); setLoadError(null); setLoadAttempt((attempt) => attempt + 1);
  }, []);
  const updateValues = useCallback((next: EditorValues) => {
    setValues(next); setErrors({}); setPreviewError(null); setAnnouncement('');
  }, []);
  const submit = useCallback(async () => {
    if (!values || !current || pending) return;
    const localErrors = validateForecasts(values, current.forecasts);
    setErrors(localErrors); setPreviewError(null);
    if (Object.keys(localErrors).length) return;
    const request = toRequest(values);
    const id = ++requestId.current;
    previewController.current?.abort();
    const controller = new AbortController();
    previewController.current = controller;
    setPending(true); setAnnouncement('');
    try {
      const response = await previewForecast(request, controller.signal);
      if (controller.signal.aborted || id !== requestId.current) return;
      setCurrent(response); setSubmittedKey(requestKey(request)); setErrors({}); setPreviewError(null); setAnnouncement('Synthetic target updated');
    } catch (reason: unknown) {
      if (controller.signal.aborted || id !== requestId.current) return;
      if (reason instanceof ApiError) setPreviewError({ message: reason.message, code: reason.code, fields: reason.fields });
      else setPreviewError({ message: messageOf(reason), fields: [] });
    } finally { if (id === requestId.current) setPending(false); }
  }, [current, pending, values]);

  if (!demo || !values || !current) {
    return <AppShell><section className="load-state" aria-live="polite">
      {loadError ? <><Notice tone="danger" title="Demo could not be loaded">{loadError}</Notice><button className="button button-primary" onClick={retryLoad}>Retry loading demo</button></> : <p>Loading synthetic fixture</p>}
    </section></AppShell>;
  }

  const liveRequest = toRequest(values);
  const stale = requestKey(liveRequest) !== submittedKey;
  const changedCenter = current.aggregate_q[2]!;
  const initialCenter = demo.initial_preview.aggregate_q[2]!;
  const fieldList = previewError?.fields.length ? <p className="error-fields">Fields: {previewError.fields.join(', ')}</p> : null;
  return <AppShell>
    <div className="page-intro"><div><span className="eyebrow">FORECAST STUDIO / LOCAL SYNTHETIC SLICE</span><h1>Forecast the time.<br /><span>Inspect the liquidity.</span></h1></div><p>Curator distributions → weighted target. The calculation is local and inspectable; execution and economic outcomes are not connected.</p></div>
    {notice ? <Notice>{notice}</Notice> : null}
    <div className="workspace">
      <div className="workspace-input"><ForecastEditor fixture={demo.fixture} values={values} errors={errors} pending={pending} onChange={updateValues} onSubmit={() => { void submit(); }} onRetry={() => { void submit(); }} onExample={() => {
        const next = values.map((row) => row.curator_id === 'alice' ? { ...row, q: [...demo.fixture.q_A_deliberate_change] } : row);
        updateValues(next); setNotice('Deliberate Alice example applied locally. Compute synthetic target to update the server result.');
      }} onRestore={() => {
        const next = initialValues(demo); updateValues(next); setNotice('Initial demo values restored locally. No chain state was changed.');
      }} onClear={() => {
        const next = initialValues(demo); updateValues(next); setNotice('Local edits restored to demo values. No on-chain data is deleted or changed.');
      }} />
        {previewError ? <Notice tone="danger" title={previewError.code ? `${previewError.code} · Preview not updated` : 'Preview request failed'}>{previewError.message}{fieldList}<p>Last successful target remains visible. Correct the input or retry the preview when the local API is available.</p></Notice> : null}
        <ExecutionPanel execution={current.execution} />
      </div>
      <div className="workspace-results">
        {stale ? <Notice title="STALE — preview not rerun">Inputs changed — preview not rerun. The displayed aggregate is the last successful server response.</Notice> : null}
        <div className="result-status"><div><span className="eyebrow">SERVER RESULT</span><strong>{current.status}</strong></div><span className="mono">centre {formatPercent(changedCenter)} · initial {formatPercent(initialCenter)}</span></div>
        <div role="status" aria-live="polite" className="sr-only">{announcement}</div>
        <DistributionChart initial={demo.initial_preview} current={current} stale={stale} />
        <details className="panel receipt-panel"><summary>Inspect exact synthetic response</summary><p>Server digest is preserved exactly. It is not a chain commitment.</p><code className="digest">{current.evidence.preview_digest}</code><pre>{JSON.stringify(current, null, 2)}</pre></details>
      </div>
    </div>
  </AppShell>;
}
