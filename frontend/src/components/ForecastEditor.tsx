import { useEffect, useRef } from 'react';
import { BINS, type DemoFixture, type ForecastInput, type ForecastPreviewRequest } from '../types/api';
import { FiveBins } from '../site/ui/charts';

export type EditorValues = ForecastInput[];
export type FieldErrors = Record<string, string>;
const binLabels = ['Far-below', 'Below', 'Center', 'Above', 'Far-above'] as const;
const wadUnit = 10n ** 18n;
function formatWad(value: bigint): string {
  const whole = value / wadUnit;
  const fractional = (value % wadUnit).toString().padStart(18, '0');
  return `${whole}.${fractional}`;
}
function vectorSumLabel(q: string[]): string {
  if (q.length !== BINS.length) return 'Enter exactly five values';
  const parsed = q.map((value) => exactDecimal(value, '', {}));
  if (parsed.some((value) => value === null)) return 'Invalid vector values';
  const validParsed = parsed.filter((value): value is bigint => value !== null);
  if (validParsed.some((value) => value <= 0n || value > wadUnit)) return 'Invalid vector values';
  const total = validParsed.reduce((sum, value) => sum + value, 0n);
  return total === wadUnit ? `${formatWad(total)} · exact` : `${formatWad(total)} · must equal 1`;
}

function exactDecimal(value: string, path: string, errors: FieldErrors): bigint | null {
  if (!/^(?:0|[1-9]\d*)(?:\.\d{1,18})?$/.test(value)) {
    errors[path] = 'Enter a plain decimal string with at most 18 fractional digits.';
    return null;
  }
  const [whole = '0', fraction = ''] = value.split('.');
  const amount = BigInt(whole) * wadUnit + BigInt((fraction + '0'.repeat(18)).slice(0, 18));
  if (amount > wadUnit) errors[path] = 'Value must be no more than 1.';
  else if (amount > 0n && amount < 10n ** 12n) errors[path] = 'Value must be at least 0.000001.';
  return amount;
}

function CuratorShape({ curator, q }: { curator: string; q: string[] }) {
  const valid = q.length === BINS.length && q.every((value) => /^(?:0|[1-9]\d*)(?:\.\d{1,18})?$/.test(value));
  if (!valid) return <p className="curator-shape is-empty">Shape appears when all five values are plain decimals.</p>;
  const tone = curator === 'alice' ? 'alice' : curator === 'bob' ? 'bob' : 'muted';
  return <div className="curator-shape"><FiveBins series={[{ key: curator, label: curator, values: q.map(Number), style: 'fill', tone }]} label={`${curator} forecast shape as entered: ${q.join(', ')}`} height={64} showLabels={false} /></div>;
}

export function validateForecasts(values: EditorValues, baseline: EditorValues = []): FieldErrors {
  const errors: FieldErrors = {};
  const sum = 10n ** 18n;
  let weightTotal = 0n;
  for (const [rowIndex, row] of values.entries()) {
    if (row.q.length !== BINS.length) errors[`forecasts.${rowIndex}.q`] = 'Enter exactly five bin values.';
    let vectorTotal = 0n;
    let vectorValid = true;
    row.q.forEach((value, binIndex) => {
      const path = `forecasts.${rowIndex}.q.${binIndex}`;
      const decimal = exactDecimal(value, path, errors);
      if (decimal !== null) {
        if (decimal <= 0n || decimal > sum) errors[path] = 'Value must be greater than 0 and no more than 1.';
        vectorTotal += decimal;
      } else vectorValid = false;
    });
    if (row.q.length === BINS.length && vectorValid && vectorTotal !== sum) errors[`forecasts.${rowIndex}.q`] = 'The five values must sum exactly to 1.';
    const weight = exactDecimal(row.weight, `forecasts.${rowIndex}.weight`, errors);
    if (weight !== null) {
      if (weight <= 0n || weight > sum) errors[`forecasts.${rowIndex}.weight`] = 'Weight must be greater than 0 and no more than 1.';
      weightTotal += weight;
    }
  }
  if (weightTotal !== sum && !Object.keys(errors).some((key) => key.endsWith('.weight')) && values.length > 0) {
    const firstDirtyIndex = values.findIndex((row, index) => row.weight !== baseline[index]?.weight);
    const weightPath = `forecasts.${firstDirtyIndex >= 0 ? firstDirtyIndex : 0}.weight`;
    errors[weightPath] = 'Curator weights must sum exactly to 1.';
  }
  return errors;
}

export function toRequest(values: EditorValues): ForecastPreviewRequest {
  return { schema_version: 1, forecasts: values.map((row) => ({ curator_id: row.curator_id, q: [...row.q], weight: row.weight })) };
}

function firstInvalidPath(values: EditorValues, errors: FieldErrors): string | undefined {
  for (const [rowIndex, row] of values.entries()) {
    for (let binIndex = 0; binIndex < row.q.length; binIndex += 1) {
      const path = `forecasts.${rowIndex}.q.${binIndex}`;
      if (errors[path]) return path;
    }
    if (errors[`forecasts.${rowIndex}.q`]) return `forecasts.${rowIndex}.q.0`;
    if (errors[`forecasts.${rowIndex}.weight`]) return `forecasts.${rowIndex}.weight`;
  }
  return undefined;
}

export function ForecastEditor({ fixture, values, errors, pending, onChange, onSubmit, onRestore, onExample, onClear, onRetry }: {
  fixture: DemoFixture; values: EditorValues; errors: FieldErrors; pending: boolean;
  onChange: (values: EditorValues) => void; onSubmit: () => void;
  onRestore: () => void; onExample: () => void; onClear: () => void; onRetry?: () => void;
}) {
  const firstError = useRef<HTMLInputElement | null>(null);
  const firstPath = firstInvalidPath(values, errors);
  useEffect(() => { if (firstPath && firstError.current) firstError.current.focus(); }, [errors, firstPath]);
  const errorsFor = (rowIndex: number, field: 'q' | 'weight', binIndex?: number): FieldErrors => {
    const fieldPath = field === 'weight' ? `forecasts.${rowIndex}.weight` : `forecasts.${rowIndex}.q.${binIndex ?? 0}`;
  const value = field === 'weight' ? values[rowIndex]?.weight ?? '' : values[rowIndex]?.q[binIndex ?? 0] ?? '';
  const own: FieldErrors = {};
  const amount = exactDecimal(value, fieldPath, own);
  if (amount !== null && amount <= 0n) own[fieldPath] = field === 'weight' ? 'Weight must be greater than 0.' : 'Value must be greater than 0.';
  if (amount !== null && field === 'q' && amount < 10n ** 12n) own[fieldPath] = 'Value must be at least 0.000001.';
  if (amount !== null && amount > wadUnit) own[fieldPath] = 'Value must be no more than 1.';
  const message = errors[fieldPath] ?? (field === 'q' && binIndex === 0 ? errors[`forecasts.${rowIndex}.q`] : undefined);
    if (message) own[fieldPath] = message;
    return own;
  };
  const inputFor = (rowIndex: number, field: 'q' | 'weight', binIndex?: number) => {
    const row = values[rowIndex];
    if (!row) return null;
    const fieldPath = field === 'weight' ? `forecasts.${rowIndex}.weight` : `forecasts.${rowIndex}.q.${binIndex ?? 0}`;
  const pathError = errorsFor(rowIndex, field, binIndex)[fieldPath];
    const error = pathError;
    const label = field === 'weight' ? `${row.curator_id} curator weight` : `${row.curator_id} ${binLabels[binIndex ?? 0]} target occupancy probability mass`;
    const id = field === 'weight' ? `weight-${row.curator_id}` : `q-${row.curator_id}-${BINS[binIndex ?? 0]}`;
    const value = field === 'weight' ? row.weight : row.q[binIndex ?? 0] ?? '';
    const descriptions = error ? `${id}-error` : undefined;
    return <div className="field" key={id}>
      <label htmlFor={id}>{field === 'weight' ? 'Weight' : binLabels[binIndex ?? 0]}</label>
      <input ref={fieldPath === firstPath ? firstError : undefined} id={id} aria-label={label} aria-invalid={error ? true : undefined} aria-describedby={descriptions} inputMode="decimal" type="text" value={value} onChange={(event) => {
        const updated = values.map((item, index) => index !== rowIndex ? item : field === 'weight' ? { ...item, weight: event.target.value } : { ...item, q: item.q.map((q, qIndex) => qIndex === binIndex ? event.target.value : q) });
        onChange(updated);
      }} />
      {error ? <small id={`${id}-error`} className="field-error" role="alert">{error}</small> : null}
    </div>;
  };
  let weightSum = 0n;
  const weightValid = values.every((row, index) => {
    const e: FieldErrors = {};
    const amount = exactDecimal(row.weight, `weight.${index}`, e);
    if (amount === null) return false;
    weightSum += amount;
    return amount > 0n && amount <= 10n ** 18n;
  });
  const weightsExact = weightValid && weightSum === 10n ** 18n;
  return <section className="panel editor-panel" aria-labelledby="editor-title">
    <div className="section-heading"><div><span className="eyebrow">01 / FORECAST INPUTS</span><h2 id="editor-title">Curator distributions</h2><p>Five exact decimal strings, in fixed bin order. Canonical plain decimals only; exponent notation is not accepted (at most 18 fractional digits). The API grammar is intentionally wider.</p></div><span className="input-order">FAR-BELOW → FAR-ABOVE</span></div>
    <form onSubmit={(event) => { event.preventDefault(); onSubmit(); }} noValidate>
      <div className="forecast-grid">
        {values.map((row, rowIndex) => {
          const changed = row.curator_id === 'alice' && row.q.some((value, index) => value !== fixture.q_A_initial[index]);
          return <fieldset className={`curator-card curator-${row.curator_id}`} key={row.curator_id}>
            <legend className="sr-only">{row.curator_id} forecast</legend>
            <div className="curator-heading"><div><span className="series-key" aria-hidden="true">{row.curator_id === 'alice' ? '◆' : '●'}</span><h3>{row.curator_id}</h3><span className="curator-id">curator_id: {row.curator_id}</span></div><span className="edit-state">{changed || row.weight !== (fixture.prior_weights[rowIndex] ?? '') ? 'EDITED' : 'UNCHANGED'}</span></div>
            <CuratorShape curator={row.curator_id} q={row.q} />
            <div className="bin-fields">{row.q.map((_value, binIndex) => inputFor(rowIndex, 'q', binIndex))}</div>
            {inputFor(rowIndex, 'weight')}
            <p className="sum-indicator">Vector sum <strong>{vectorSumLabel(row.q)}</strong></p>
          </fieldset>;
        })}
      </div>
    <div className="weight-total" aria-live="polite"><span>Curator weight sum</span><strong className={weightsExact ? 'sum-ok' : 'sum-bad'}>{formatWad(weightSum)}{weightsExact ? ' · exact' : ' · must equal 1'}</strong></div>
      <div className="editor-actions">
        <button className="button button-primary" type="submit" disabled={pending}>{pending ? 'Computing…' : 'Compute synthetic target'}</button>
        <button className="button button-secondary" type="button" onClick={onExample}>Apply deliberate Alice example</button>
        <button className="button button-quiet" type="button" onClick={onRestore}>Restore initial</button>
        <button className="button button-quiet" type="button" onClick={onClear}>Clear local edits</button>
        {onRetry ? <button className="button button-secondary" type="button" onClick={onRetry}>Retry preview</button> : null}
      </div>
    </form>
  </section>;
}
