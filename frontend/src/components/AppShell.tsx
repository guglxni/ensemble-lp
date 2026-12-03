import type { ReactNode } from 'react';

// Build-time flag set by the hosted (public demo) build; local builds keep the local-only labelling.
const hosted = () => import.meta.env.VITE_HOSTED_DEMO === 'true';

const steps = ['Forecast', 'Aggregate', 'Apply', 'Observe', 'Account'] as const;
export function AppShell({ children }: { children: ReactNode }) {
  const isHosted = hosted();
  return <div className="app-shell">
    <div className="studio-topline">
      <p className="descriptor">Forecast studio</p>
      <span className="local-chip">{isHosted ? 'HOSTED DEMO' : 'LOCAL CONSOLE'}</span>
    </div>
    <div className="synthetic-banner" role="note">
      <span className="boundary-mark" aria-hidden="true" />
      {isHosted
        ? <div><strong>SYNTHETIC DEMO (hosted)</strong><p>Arithmetic and interface behavior are real in this hosted demo; there is no wallet, chain connection, or economic outcome, and nothing you enter is stored.</p></div>
        : <div><strong>SYNTHETIC / LOCAL ONLY</strong><p>Arithmetic and interface behavior are real in this local slice; chain execution and economic outcomes are not connected.</p></div>}
    </div>
    <nav className="step-rail" aria-label="Workflow" tabIndex={0}>
      {steps.map((step, index) => <div className={index < 2 ? 'step step-available' : 'step step-unavailable'} key={step}>
        <span className="step-number">0{index + 1}</span><span>{step}</span>{index > 1 ? <span className="step-state">UNAVAILABLE</span> : null}
      </div>)}
    </nav>
    <div id="studio" className="studio-body">{children}</div>
  </div>;
}
