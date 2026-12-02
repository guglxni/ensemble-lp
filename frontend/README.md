# EnsembleLP frontend

Local synthetic forecast console only. It has no wallet, chain execution, deployment, or economic-outcome path.

## Authoritative source and generated artifacts

TypeScript and TSX are the only authoritative application and test modules. `npm run typecheck` is non-emitting and includes `vite.config.ts`; Vite resolves only `.ts`, `.tsx`, and `.json` for extensionless imports, and Vitest collects only `src/**/*.test.ts` and `src/**/*.test.tsx`.

Every Vite/Vitest package script (`dev`, `build`, and `test`) passes `--config vite.config.ts` explicitly. This pins the real dev, build, and test entrypoint to the TypeScript policy even while a generated `vite.config.js` remains in the tree; the generated JS config cannot select the runtime module graph. Do not remove or bypass these flags when invoking the package scripts.

Retained in-source `.js`, `.d.ts`, and `.tsbuildinfo` files are generated baseline artifacts. They are **not** authoritative source, runtime, test, build, or delivery inputs. Do not edit them as independent implementations. Their destructive cleanup is a separate coordinator decision.

`.demo.json` is likewise retained only as a stale, non-evidence baseline artifact. Its WAD vectors are invalid, it is not a canonical fixture, and it is unreferenced by the application, tests, and build. It must never be used as a network/error fallback or as proof of a working demo.

## Decimal editor contract

The editor intentionally accepts a narrower grammar than the local API: canonical plain decimals only, with no exponent notation and at most 18 fractional digits. It does not silently normalize exponent input. Server-response parsers remain compatible with the backend decimal grammar, including bounded exponent forms where applicable, and preserve the exact valid wire strings for display and raw receipts.

## Phone CSS contract

At the `max-width: 640px` breakpoint, `.bin-fields` uses `grid-template-columns: 1fr`, so all five vector inputs stack in one readable column. Inputs retain `width: 100%`, `min-width: 0`, and a 44px height; action targets remain at least 44px. `src/test/styles.test.ts` checks this source contract. Real-browser 320px/640px geometry, clipping, keyboard, and screen-reader checks remain separate acceptance work.

## Commands

```sh
npm run test -- --run
npm run typecheck
npm run build
```
