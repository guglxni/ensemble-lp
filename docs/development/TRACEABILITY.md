# EnsembleLP implementation traceability

This ledger is intentionally explicit about what each new artifact proves. “Done” means the named local behavior has current evidence; it does not close a future protocol gate.

| ID | Source requirement | Implementation artifact | Verification | Current disposition |
|---|---|---|---|---|
| U0-01 | Canonical five-bin fixture | `research/integrator/math-fixture.json`, `backend/ensemblelp/fixtures.py` | Fixture hash and backend fixture tests | **U1 accepted locally** |
| U0-02 | Exact aggregate example | `backend/ensemblelp/domain.py` | Initial 30%, changed 35%, WAD sum tests | **U1 accepted locally** |
| U0-03 | Relative log score and bounded update | `backend/ensemblelp/calibration.py` | Score/sign/weight regression tests | **U1 accepted locally** |
| U0-04 | Truthful local HTTP boundary | `backend/ensemblelp/api.py` | TestClient health/demo/error tests | **U1 accepted locally** |
| U2-01 | Curator edit → aggregate display | `frontend/src/components/ForecastEditor.tsx`, `App.tsx` | Rendered edit/submit test | U2 in progress |
| U2-02 | Target is not actual allocation | `ExecutionPanel.tsx` | Status/copy tests | U2 in progress |
| U2-03 | Loading/error/stale behavior | `App.tsx`, `api/client.ts`, `Notice.tsx` | Network, server and dirty-state tests | U2 in progress |
| U3-01 | Observation provenance | `ObservationPanel.tsx` | Synthetic vs protocol-empty tests | U3 pending |
| U3-02 | Calibration is not LP alpha | `CalibrationPanel.tsx` | Nats/reference/copy tests | U3 pending |
| U3-03 | Economics unavailable | `EconomicsPanel.tsx` | No fabricated NAV/APY/fee tests | U3 pending |
| U3-04 | Export exact local evidence | `EvidencePanel.tsx` | Digest/copy/download tests | U3 pending |
| UX-01 | Accessible exact inputs | Labels, fieldsets, focus and error associations | Testing Library + manual/browser check if available | U2/U3 pending |
| UX-02 | Responsive calm console | `tokens.css`, `app.css` | Build plus actual viewport check if available | U2/U3 pending |
| LOOP-01 | Durable bounded loop | `docs/development/LOOP-ENGINEERING.md`, U4 runner | Hash/stop/failure tests | U4 pending |
| GATE-V4 | Real v4 adapter and accounting | Not implemented | Requires U5 source/license/compiler/protocol tests | **Closed** |
| GATE-EXIT | Principal/fee/exit settlement | Not implemented | Requires exact pinned-source tests and gas profile | **Closed** |
| GATE-LIVE | Wallet/testnet/deployment | Not implemented | Requires new explicit authorization | **Closed** |
| GATE-EVENT | UHI11 eligibility/submission | Not implemented | Official verification and user action required | **Closed** |

## Evidence layers

- **Design evidence:** this document, AIDLC artifacts and the reviewed specification inputs.
- **Local behavior evidence:** backend tests, frontend tests, typecheck/build and real HTTP responses.
- **Independent review evidence:** fresh spec and quality reviews bound to current hashes.
- **Protocol evidence:** absent until U5/U6 actually execute against selected real dependencies and chains.

No row may be upgraded from local behavior to protocol evidence by changing its label alone.
