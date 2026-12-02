# Coordinator browser QA addendum — specification repair 03

Real pinned Vite/Uvicorn loopback servers were started for the symmetric roster-weight check and stopped afterward. Browser session `ensemblelp-kimi-qa-spec03` used the local UI at 1440px with runtime error/unhandled-rejection capture.

- Alice weight `0.50 → 0.49`, Bob unchanged: focus `weight-alice`, Alice `aria-invalid=true`, Bob no invalid marker, exactly one `Curator weights must sum exactly to 1.` alert, zero preview calls, no runtime errors.
- Bob weight `0.50 → 0.49`, Alice unchanged: focus `weight-bob`, Bob `aria-invalid=true`, Alice no invalid marker, exactly one alert, zero preview calls, no runtime errors.

This confirms the public behavior on the repaired TypeScript graph, complementing the 35 frontend tests that also cover both-dirty, deterministic fallback, successful-preview baseline and server-error baseline cases. No external/network protocol, wallet, chain, deployment or credential action occurred.
