import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
export function StatusBadge({ children, tone = 'muted' }) {
    return _jsxs("span", { className: `status-badge status-${tone}`, children: [_jsx("span", { "aria-hidden": "true", className: "status-dot" }), children] });
}
