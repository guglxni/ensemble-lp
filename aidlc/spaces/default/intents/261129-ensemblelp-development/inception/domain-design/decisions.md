# Domain design decisions

- Use exact decimal strings at the HTTP boundary and deterministic rational/WAD handling internally.
- Keep the local API independent of future Solidity ABI names; a real adapter requires a reviewed translation.
- Return explicit execution/economics absence on every preview instead of omitting fields.
- Use a single typed frontend API client and a single field-mapping ledger.
- Prefer native accessible controls and SVG+table over a large UI/chart dependency for this narrow slice.
- Keep all future chain, oracle, callback and financial capabilities outside U1–U4.
