# External dependency map

| Dependency | Use in local slice | Verification/adoption boundary |
|---|---|---|
| Python 3.14 | Backend runtime | Actual interpreter and package versions recorded |
| FastAPI/Pydantic/Uvicorn | Loopback HTTP API | Install and import/test locally; no public exposure |
| pytest/httpx | Backend behavior tests | Real test discovery and named cases |
| React/TypeScript/Vite | Frontend build | Lockfile, typecheck and production build |
| Vitest/Testing Library | Frontend behavior tests | Real rendered user paths |
| Existing `research/integrator/math-fixture.json` | Canonical synthetic input | Hash and fixture invariants checked |
| awslabs/aidlc-workflows v2.11.5 | Methodology reference | Exact tag/commit inspected; no native Hermes runtime claim |
| Uniswap v4/core/periphery | Future U5 only | No adoption or execution in U1–U4 |
| Chainlink/Reactive/provider APIs | Future gated integrations | No credentials or calls |

No external service is required for the canonical local demo beyond installing the declared development dependencies.
