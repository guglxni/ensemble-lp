import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useEffect, useRef } from 'react';
import { BINS } from '../types/api';
const binLabels = ['Far-below', 'Below', 'Center', 'Above', 'Far-above'];
const wadUnit = 10n ** 18n;
function formatWad(value) {
    const whole = value / wadUnit;
    const fractional = (value % wadUnit).toString().padStart(18, '0');
    return `${whole}.${fractional}`;
}
function vectorSumLabel(q) {
    if (q.length !== BINS.length)
        return 'Enter exactly five values';
    const parsed = q.map((value) => exactDecimal(value, '', {}));
    if (parsed.some((value) => value === null))
        return 'Invalid vector values';
    const validParsed = parsed.filter((value) => value !== null);
    if (validParsed.some((value) => value <= 0n || value > wadUnit))
        return 'Invalid vector values';
    const total = validParsed.reduce((sum, value) => sum + value, 0n);
    return total === wadUnit ? `${formatWad(total)} · exact` : `${formatWad(total)} · must equal 1`;
}
function exactDecimal(value, path, errors) {
    if (!/^(?:0|[1-9]\d*)(?:\.\d{1,18})?$/.test(value)) {
        errors[path] = 'Enter a plain decimal string with at most 18 fractional digits.';
        return null;
    }
    const [whole = '0', fraction = ''] = value.split('.');
    const amount = BigInt(whole) * wadUnit + BigInt((fraction + '0'.repeat(18)).slice(0, 18));
    if (amount > wadUnit)
        errors[path] = 'Value must be no more than 1.';
    else if (amount > 0n && amount < 10n ** 12n)
        errors[path] = 'Value must be at least 0.000001.';
    return amount;
}
export function validateForecasts(values) {
    const errors = {};
    const sum = 10n ** 18n;
    let weightTotal = 0n;
    for (const [rowIndex, row] of values.entries()) {
        if (row.q.length !== BINS.length)
            errors[`forecasts.${rowIndex}.q`] = 'Enter exactly five bin values.';
        let vectorTotal = 0n;
        let vectorValid = true;
        row.q.forEach((value, binIndex) => {
            const path = `forecasts.${rowIndex}.q.${binIndex}`;
            const decimal = exactDecimal(value, path, errors);
            if (decimal !== null) {
                if (decimal <= 0n || decimal > sum)
                    errors[path] = 'Value must be greater than 0 and no more than 1.';
                vectorTotal += decimal;
            }
            else
                vectorValid = false;
        });
        if (row.q.length === BINS.length && vectorValid && vectorTotal !== sum)
            errors[`forecasts.${rowIndex}.q`] = 'The five values must sum exactly to 1.';
        const weight = exactDecimal(row.weight, `forecasts.${rowIndex}.weight`, errors);
        if (weight !== null) {
            if (weight <= 0n || weight > sum)
                errors[`forecasts.${rowIndex}.weight`] = 'Weight must be greater than 0 and no more than 1.';
            weightTotal += weight;
        }
    }
    if (weightTotal !== sum && !Object.keys(errors).some((key) => key.endsWith('.weight'))) {
        const weightPath = `forecasts.${values.length - 1}.weight`;
        errors[weightPath] = 'Curator weights must sum exactly to 1.';
    }
    return errors;
}
export function toRequest(values) {
    return { schema_version: 1, forecasts: values.map((row) => ({ curator_id: row.curator_id, q: [...row.q], weight: row.weight })) };
}
export function ForecastEditor({ fixture, values, errors, pending, onChange, onSubmit, onRestore, onExample, onClear, onRetry }) {
    const firstError = useRef(null);
    useEffect(() => { if (Object.keys(errors).length && firstError.current)
        firstError.current.focus(); }, [errors]);
    const errorsFor = (rowIndex, field, binIndex) => {
        const fieldPath = field === 'weight' ? `forecasts.${rowIndex}.weight` : `forecasts.${rowIndex}.q.${binIndex ?? 0}`;
        const value = field === 'weight' ? values[rowIndex]?.weight ?? '' : values[rowIndex]?.q[binIndex ?? 0] ?? '';
        const own = {};
        const amount = exactDecimal(value, fieldPath, own);
        if (amount !== null && (field === 'weight' ? amount <= 0n : amount < 10n ** 12n))
            own[fieldPath] = field === 'weight' ? 'Weight must be greater than 0.' : 'Value must be at least 0.000001.';
        if (amount !== null && amount > wadUnit)
            own[fieldPath] = 'Value must be no more than 1.';
        const weightMismatch = field === 'weight' && Object.keys(errors).some((path) => path.endsWith('.weight'));
        const message = errors[fieldPath] ?? (field === 'q' ? errors[`forecasts.${rowIndex}.q`] : weightMismatch ? 'Curator weights must sum exactly to 1.' : undefined);
        if (message)
            own[fieldPath] = message;
        return own;
    };
    const inputFor = (rowIndex, field, binIndex) => {
        const row = values[rowIndex];
        if (!row)
            return null;
        const fieldPath = field === 'weight' ? `forecasts.${rowIndex}.weight` : `forecasts.${rowIndex}.q.${binIndex ?? 0}`;
        const pathError = errorsFor(rowIndex, field, binIndex)[fieldPath];
        const error = pathError;
        const label = field === 'weight' ? `${row.curator_id} curator weight` : `${row.curator_id} ${binLabels[binIndex ?? 0]} target occupancy probability mass`;
        const id = field === 'weight' ? `weight-${row.curator_id}` : `q-${row.curator_id}-${BINS[binIndex ?? 0]}`;
        const value = field === 'weight' ? row.weight : row.q[binIndex ?? 0] ?? '';
        const descriptions = error ? `${id}-error` : undefined;
        return _jsxs("div", { className: "field", children: [_jsx("label", { htmlFor: id, children: field === 'weight' ? 'Weight' : binLabels[binIndex ?? 0] }), _jsx("input", { ref: error && !firstError.current ? firstError : undefined, id: id, "aria-label": label, "aria-invalid": error ? true : undefined, "aria-describedby": descriptions, inputMode: "decimal", type: "text", value: value, onChange: (event) => {
                        const updated = values.map((item, index) => index !== rowIndex ? item : field === 'weight' ? { ...item, weight: event.target.value } : { ...item, q: item.q.map((q, qIndex) => qIndex === binIndex ? event.target.value : q) });
                        onChange(updated);
                    } }), error ? _jsx("small", { id: `${id}-error`, className: "field-error", children: error }) : null] }, id);
    };
    let weightSum = 0n;
    const weightValid = values.every((row, index) => {
        const e = {};
        const amount = exactDecimal(row.weight, `weight.${index}`, e);
        if (amount === null)
            return false;
        weightSum += amount;
        return amount > 0n && amount <= 10n ** 18n;
    });
    const weightsExact = weightValid && weightSum === 10n ** 18n;
    return _jsxs("section", { className: "panel editor-panel", "aria-labelledby": "editor-title", children: [_jsxs("div", { className: "section-heading", children: [_jsxs("div", { children: [_jsx("span", { className: "eyebrow", children: "01 / FORECAST INPUTS" }), _jsx("h2", { id: "editor-title", children: "Curator distributions" }), _jsx("p", { children: "Five exact decimal strings, in fixed bin order." })] }), _jsx("span", { className: "input-order", children: "FAR-BELOW \u2192 FAR-ABOVE" })] }), _jsxs("form", { onSubmit: (event) => { event.preventDefault(); onSubmit(); }, noValidate: true, children: [_jsx("div", { className: "forecast-grid", children: values.map((row, rowIndex) => {
                            const changed = row.curator_id === 'alice' && row.q.some((value, index) => value !== fixture.q_A_initial[index]);
                            return _jsxs("fieldset", { className: `curator-card curator-${row.curator_id}`, children: [_jsxs("legend", { className: "sr-only", children: [row.curator_id, " forecast"] }), _jsxs("div", { className: "curator-heading", children: [_jsxs("div", { children: [_jsx("span", { className: "series-key", "aria-hidden": "true", children: row.curator_id === 'alice' ? '◆' : '●' }), _jsx("h3", { children: row.curator_id }), _jsxs("span", { className: "curator-id", children: ["curator_id: ", row.curator_id] })] }), _jsx("span", { className: "edit-state", children: changed || row.weight !== (fixture.prior_weights[rowIndex] ?? '') ? 'EDITED' : 'UNCHANGED' })] }), _jsx("div", { className: "bin-fields", children: row.q.map((_value, binIndex) => inputFor(rowIndex, 'q', binIndex)) }), inputFor(rowIndex, 'weight'), _jsxs("p", { className: "sum-indicator", children: ["Vector sum ", _jsx("strong", { children: vectorSumLabel(row.q) })] })] }, row.curator_id);
                        }) }), _jsxs("div", { className: "weight-total", "aria-live": "polite", children: [_jsx("span", { children: "Curator weight sum" }), _jsxs("strong", { className: weightsExact ? 'sum-ok' : 'sum-bad', children: [formatWad(weightSum), weightsExact ? ' · exact' : ' · must equal 1'] })] }), Object.entries(errors).filter(([path]) => path.endsWith('.weight')).map(([path, message]) => _jsx("p", { id: `error-${path.replaceAll('.', '-')}`, className: "field-error", role: "alert", children: path.split('.')[1] === undefined ? message : `${values[Number(path.split('.')[1])]?.curator_id ?? 'Curator'} weight: ${message}` }, path)), _jsxs("div", { className: "editor-actions", children: [_jsx("button", { className: "button button-primary", type: "submit", disabled: pending, children: pending ? 'Computing…' : 'Compute synthetic target' }), _jsx("button", { className: "button button-secondary", type: "button", onClick: onExample, children: "Apply deliberate Alice example" }), _jsx("button", { className: "button button-quiet", type: "button", onClick: onRestore, children: "Restore initial" }), _jsx("button", { className: "button button-quiet", type: "button", onClick: onClear, children: "Clear local edits" }), onRetry ? _jsx("button", { className: "button button-secondary", type: "button", onClick: onRetry, children: "Retry preview" }) : null] })] })] });
}
