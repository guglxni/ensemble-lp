import { useCallback, useEffect, useRef, useState } from 'react';
import { getHealth } from '../../api/client';
import type { HealthResponse } from '../../types/api';
import { hostedDemoUrl, runtimeEnvironment, type RuntimeEnvironment } from '../config';
import { href } from '../router';
import { Chip, ExternalLink } from '../ui/primitives';

export type HealthState =
  | { kind: 'checking' }
  | { kind: 'online'; health: HealthResponse; checkedAt: string }
  | { kind: 'offline'; reason: string; checkedAt: string };

const TIMEOUT_MS = 6000;

export function useHealth() {
  const [state, setState] = useState<HealthState>({ kind: 'checking' });
  const controller = useRef<AbortController | null>(null);
  const check = useCallback(() => {
    controller.current?.abort();
    const current = new AbortController();
    controller.current = current;
    setState({ kind: 'checking' });
    const timer = window.setTimeout(() => current.abort(), TIMEOUT_MS);
    const stamp = () => new Date().toISOString().slice(11, 19) + ' UTC';
    getHealth(current.signal)
      .then((health) => { if (controller.current === current) setState({ kind: 'online', health, checkedAt: stamp() }); })
      .catch((reason: unknown) => {
        if (controller.current !== current) return;
        const message = current.signal.aborted ? `No response within ${TIMEOUT_MS / 1000} s.` : reason instanceof Error ? reason.message : 'Request failed.';
        setState({ kind: 'offline', reason: message, checkedAt: stamp() });
      })
      .finally(() => window.clearTimeout(timer));
  }, []);
  useEffect(() => {
    check();
    return () => { const active = controller.current; controller.current = null; active?.abort(); };
  }, [check]);
  return { state, check };
}

const ENVIRONMENT_LABEL: Record<RuntimeEnvironment, string> = { local: 'Local dev', hosted: 'Hosted demo', preview: 'Static preview' };

export function LiveDemoCard() {
  const { state, check } = useHealth();
  const environment = runtimeEnvironment();
  const hosted = hostedDemoUrl();
  const sameOrigin = hosted !== null && hosted === window.location.origin;
  return <section className="section" aria-labelledby="live">
    <header className="section-head">
      <p className="eyebrow">Service · API status</p>
      <h2 id="live" tabIndex={-1}>Running right now.</h2>
      <p className="lead">This card checks the site API from your browser. The forecast studio reads the live epoch on the chain you select.</p>
    </header>
    <div className="live-grid">
      <article className="live-card" aria-labelledby="live-hosted">
        <h3 id="live-hosted">Hosted demo</h3>
        {hosted ? <>
          <p className="live-url"><ExternalLink href={hosted}>{hosted.replace(/^https?:\/\//, '')}</ExternalLink></p>
          <p className="fine">{sameOrigin ? 'You are on the hosted demo now.' : 'Health below is checked against this page\u2019s own origin; open the hosted demo to check it there.'}</p>
        </> : <>
          <p className="live-url"><Chip tone="notice">Deploying</Chip></p>
          <p className="fine">The hosted URL is not published in this build yet. Run the stack locally with the commands in the README.</p>
        </>}
        <p className="fine">The forecast studio is the live epoch. A transaction is sent only after the connected wallet confirms it.</p>
      </article>
      <article className="live-card" aria-labelledby="live-api">
        <div className="live-card-head">
          <h3 id="live-api">This origin's API</h3>
          <Chip tone="neutral" shape="square">{ENVIRONMENT_LABEL[environment]}{environment === 'local' ? ` · ${window.location.host}` : ''}</Chip>
        </div>
        <div className={`health health-${state.kind}`} aria-live="polite" aria-busy={state.kind === 'checking'}>
          {state.kind === 'checking' ? <p><Chip tone="neutral" shape="ring">Checking</Chip> <span className="muted">GET /api/v1/health…</span></p> : null}
          {state.kind === 'online' ? <>
            <p><Chip tone="signal">Online</Chip> <span className="muted">checked {state.checkedAt}</span></p>
            <dl className="kv">
              <div><dt>service</dt><dd><code>{state.health.service}</code> v{state.health.version}</dd></div>
              <div><dt>mode</dt><dd><code>{state.health.mode === 'WALLET_DEMO' ? 'live epoch' : 'local API'}</code></dd></div>
              <div><dt>chain_effects</dt><dd><code>false</code></dd></div>
            </dl>
          </> : null}
          {state.kind === 'offline' ? <>
            <p><Chip tone="danger">Offline</Chip> <span className="muted">checked {state.checkedAt}</span></p>
            <p className="fine">{state.reason} The deployment and research pages are bundled and work without this API. The forecast studio reads the chain directly.</p>
          </> : null}
        </div>
        <p className="fine"><code>status: ok</code> means the HTTP process is alive, not that a pool, oracle or protocol is healthy.</p>
        <div className="cta-row compact">
          <button type="button" className="button-link" onClick={check} disabled={state.kind === 'checking'}>Check again</button>
          <a className="button-link primary" href={href.studio()}>Open the studio</a>
        </div>
      </article>
    </div>
  </section>;
}
