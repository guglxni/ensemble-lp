import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
export function Notice({ children, tone = 'notice', title }) {
    return _jsxs("div", { className: `notice notice-${tone}`, role: tone === 'danger' ? 'alert' : 'note', children: [title ? _jsx("strong", { children: title }) : null, _jsx("div", { children: children })] });
}
