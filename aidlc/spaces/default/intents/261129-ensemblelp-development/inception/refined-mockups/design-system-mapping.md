# Design-system mapping

| UI-UX token/concept | Frontend implementation | Backend/evidence meaning |
|---|---|---|
| `signal` mint | Primary compute action and target series | Computed synthetic target, never profit |
| `alice` lilac | Alice input/series | Curator identity and q vector |
| `bob` cyan | Bob input/series | Curator identity and q vector |
| `observed` off-white | Synthetic observed series | Declared math-example outcome |
| `notice` amber | Stale/unavailable/warning | Missing source, dirty input or closed capability |
| `danger` coral | Validation/server failure | Structured local/API error |
| Mono numeric cells | Vector/WAD/digest/tick values | Exact strings; no float conversion |
| Target/actual split | ExecutionPanel | `NOT_ATTEMPTED`, null transaction, empty actual arrays |
| Synthetic boundary | AppShell/banner | `source=SYNTHETIC`, `not_chain_commitment=true` |
