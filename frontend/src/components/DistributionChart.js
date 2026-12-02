import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { StatusBadge } from './StatusBadge';
function percent(value) {
    const [whole = '0', fraction = ''] = value.split('.');
    const units = BigInt(whole) * 100n + BigInt((fraction + '00').slice(0, 2));
    const tail = fraction.slice(2).replace(/0+$/, '');
    return tail ? `${units}.${tail}%` : `${units}%`;
}
function ratio(value) {
    if (!/^(?:0|[1-9]\d*)(?:\.\d{1,18})?$/.test(value))
        return 0n;
    const [whole = '0', fraction = ''] = value.split('.');
    return BigInt(whole) * 10n ** 18n + BigInt((fraction + '0'.repeat(18)).slice(0, 18));
}
const labels = { 'far-below': 'Far-below', below: 'Below', center: 'Center', above: 'Above', 'far-above': 'Far-above' };
export function DistributionChart({ initial, current, stale }) {
    const bins = initial.bins;
    const currentValues = current.aggregate_q;
    const initialValues = initial.aggregate_q;
    const width = 520;
    const rowHeight = 48;
    const barMax = 340n;
    return _jsxs("section", { className: "panel distribution-panel", "aria-labelledby": "distribution-title", children: [_jsxs("div", { className: "section-heading", children: [_jsxs("div", { children: [_jsx("span", { className: "eyebrow", children: "02 / AGGREGATE TARGET" }), _jsx("h2", { id: "distribution-title", children: "Target occupancy distribution" }), _jsx("p", { children: "Server-computed comparison \u00B7 exact decimals" })] }), _jsx(StatusBadge, { tone: stale ? 'notice' : 'signal', children: stale ? 'STALE' : current.status })] }), _jsxs("div", { className: "target-summary", children: [_jsxs("div", { children: [_jsx("span", { children: "Target centre occupancy mass" }), _jsx("strong", { children: percent(currentValues[2] ?? '0') }), _jsxs("span", { className: "summary-detail", children: ["initial ", percent(initialValues[2] ?? '0'), " ", _jsx("span", { "aria-hidden": "true", children: "\u2192" }), " current ", percent(currentValues[2] ?? '0')] })] }), _jsx("p", { children: "target occupancy probability mass" })] }), _jsx("p", { className: "chart-summary", children: "Comparison of initial target and current synthetic target across five ordered bins. Exact decimal strings are listed below." }), _jsxs("svg", { className: "distribution-svg", viewBox: `0 0 ${width} ${rowHeight * bins.length + 12}`, role: "img", "aria-labelledby": "chart-title chart-desc", children: [_jsx("title", { id: "chart-title", children: "Distribution comparison" }), _jsx("desc", { id: "chart-desc", children: "Initial target bars use an outlined diamond marker and the current target uses a filled circle marker; table values below remain exact." }), bins.map((bin, index) => {
                        const y = index * rowHeight + 8;
                        const old = ratio(initialValues[index] ?? '0');
                        const now = ratio(currentValues[index] ?? '0');
                        const oldWidth = Number(old * barMax / 10n ** 18n);
                        const nowWidth = Number(now * barMax / 10n ** 18n);
                        return _jsxs("g", { children: [_jsx("text", { x: "0", y: y + 15, className: "svg-bin", children: labels[bin] }), _jsx("path", { d: `M 104 ${y + 10} l 5 5 -5 5 -5 -5 z`, className: "svg-initial-marker" }), _jsx("rect", { x: "118", y: y + 7, width: oldWidth, height: "8", rx: "2", className: "bar-initial" }), _jsx("circle", { cx: "108", cy: y + 31, r: "4", className: "svg-current-marker" }), _jsx("rect", { x: "118", y: y + 27, width: nowWidth, height: "10", rx: "2", className: "bar-current" })] }, bin);
                    }), _jsx("text", { x: "118", y: rowHeight * bins.length + 8, className: "svg-axis", children: "0" }), _jsx("text", { x: "458", y: rowHeight * bins.length + 8, className: "svg-axis", children: "100%" })] }), _jsxs("div", { className: "chart-legend", children: [_jsxs("span", { children: [_jsx("i", { className: "legend-diamond", "aria-hidden": "true" }), " Initial target"] }), _jsxs("span", { children: [_jsx("i", { className: "legend-circle", "aria-hidden": "true" }), " Current synthetic target"] })] }), _jsx("p", { className: "table-scroll-label", children: "Exact target occupancy probability mass values (table scrolls horizontally on narrow screens)" }), _jsx("div", { className: "table-scroll", role: "region", "aria-label": "Scrollable exact target occupancy probability mass table", tabIndex: 0, children: _jsxs("table", { "aria-label": "Exact target occupancy probability mass by bin", children: [_jsx("thead", { children: _jsxs("tr", { children: [_jsx("th", { scope: "col", children: "Bin" }), _jsx("th", { scope: "col", children: "Initial target" }), _jsx("th", { scope: "col", children: "Current target" })] }) }), _jsx("tbody", { children: bins.map((bin, index) => _jsxs("tr", { children: [_jsx("th", { scope: "row", children: labels[bin] }), _jsx("td", { children: initialValues[index] }), _jsx("td", { children: currentValues[index] })] }, bin)) })] }) }), _jsxs("div", { className: "source-line", children: [_jsx(StatusBadge, { tone: "notice", children: "SYNTHETIC" }), _jsx("span", { children: "Local weighted arithmetic \u00B7 not an on-chain commitment" })] })] });
}
