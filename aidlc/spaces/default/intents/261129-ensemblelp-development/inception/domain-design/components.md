# Domain components

| Component | Responsibility | Consumer | Trust boundary |
|---|---|---|---|
| Fixture loader | Read canonical synthetic values | Demo endpoint/UI | Fixture is not market or chain evidence |
| Forecast domain | Validate and aggregate exact vectors | Preview endpoint | Deterministic local arithmetic only |
| Calibration domain | Relative log score and bounded weights | Calibration endpoint/UI | Nats/influence, not LP return |
| API error envelope | Structured validation/failure | API client/UI | No fallback success or secret leakage |
| Forecast editor | Controlled exact input | API client | Local edit state, not commitment |
| Execution panel | Display explicit execution absence | Reviewer | No position/transaction inference |
| Evidence export | Preserve exact response/digest | Reviewer | Local SHA-256, not chain commitment |
| Future v4 adapter | Real position/observation/accounting | U5 | Not implemented or admitted |
