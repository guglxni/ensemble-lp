import type { ReactNode } from 'react';

// Build-time flag set by the hosted (public demo) build; local builds keep the local-only labelling.
const hosted = () => import.meta.env.VITE_HOSTED_DEMO === 'true';

const steps = ['Forecast', 'Aggregate', 'Apply', 'Observe', 'Account'] as const;
export function AppShell({ children }: { children: ReactNode }) {
  const isHosted = hosted();
  return <div className="app-shell">
    <header className="topbar">
      <a className="brand" href="#studio" aria-label="EnsembleLP studio">ensemble<span>LP</span></a>
      <p className="descriptor">Forecast the time. Inspect the liquidity.</p>
      <span className="local-chip">{isHosted ? 'HOSTED DEMO' : 'LOCAL CONSOLE'}</span>
    </header>
    <div className="synthetic-banner" role="note">
      <span className="boundary-mark" aria-hidden="true" />
      {isHosted
        ? <div><strong>SYNTHETIC DEMO (hosted)</strong><p>Arithmetic and interface behavior are real in this hosted demo; there is no wallet, chain connection, or economic outcome, and nothing you enter is stored.</p></div>
        : <div><strong>SYNTHETIC / LOCAL ONLY</strong><p>Arithmetic and interface behavior are real in this local slice; chain execution and economic outcomes are not connected.</p></div>}
    </div>
    <nav className="step-rail" aria-label="Workflow">
      {steps.map((step, index) => <div className={index < 2 ? 'step step-available' : 'step step-unavailable'} key={step}>
        <span className="step-number">0{index + 1}</span><span>{step}</span>{index > 1 ? <span className="step-state">UNAVAILABLE</span> : null}
      </div>)}
    </nav>
    <main id="studio">{children}</main>
  </div>;
}
