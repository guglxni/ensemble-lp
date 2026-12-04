import { lazy, Suspense, useEffect, useRef, useState } from 'react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { WagmiProvider } from 'wagmi';
import { wagmiConfig } from '../live/wagmi';
import { DOCS, EVENT, PROJECT_ID, REPO_URL, TRACK } from './config';
import { href, useHashRoute, type Route, type View } from './router';
import { Landing } from './landing/Landing';
import { HeaderWallet, LiveView } from './live/LiveView';
import { BinMark, ExternalLink } from './ui/primitives';
import { revealAndFocus, scrollToTop } from './ui/scroll';

const Studio = lazy(() => import('../App').then((module) => ({ default: module.App })));
const Deployments = lazy(() => import('./deployments/DeploymentsView'));
const Research = lazy(() => import('./research/ResearchView'));

const NAV: Array<{ label: string; to: string; view: View; section?: string }> = [
  { label: 'Live epoch', to: href.live(), view: 'live' },
  { label: 'How it works', to: href.section('how'), view: 'home', section: 'how' },
  { label: 'Studio', to: href.studio(), view: 'studio' },
  { label: 'Deployments', to: href.deployments(), view: 'deployments' },
  { label: 'Research', to: href.research(), view: 'research' },
  { label: 'Evidence', to: href.section('evidence'), view: 'home', section: 'evidence' },
];

const TITLES: Record<View, string> = {
  home: 'EnsembleLP · Forecast the time. Inspect the liquidity.',
  live: 'Live epoch · EnsembleLP',
  studio: 'Forecast studio · EnsembleLP',
  deployments: 'On-chain deployments · EnsembleLP',
  research: 'Research foundations · EnsembleLP',
};

function SiteHeader({ route }: { route: Route }) {
  const [open, setOpen] = useState(false);
  useEffect(() => setOpen(false), [route.view, route.param]);
  return <header className="site-header">
    <div className="site-header-inner">
      <a className="brand" href={href.home()} aria-label="EnsembleLP home"><BinMark size={26} /><span>ensemble<b>LP</b></span></a>
      <div className="header-end">
        <HeaderWallet />
        <button type="button" className="menu-toggle" aria-expanded={open} aria-controls="site-nav" onClick={() => setOpen((value) => !value)}>Menu</button>
      </div>
      <nav id="site-nav" className={`site-nav${open ? ' is-open' : ''}`} aria-label="Primary">
        <ul>
          {NAV.map((item) => {
            const current = item.section ? route.view === 'home' && route.param === item.section : route.view === item.view;
            return <li key={item.label}><a href={item.to} aria-current={current ? (item.section ? 'location' : 'page') : undefined}>{item.label}</a></li>;
          })}
        </ul>
        <ExternalLink className="nav-github" href={REPO_URL}>GitHub <span aria-hidden="true">↗</span></ExternalLink>
      </nav>
    </div>
  </header>;
}

function SiteFooter() {
  return <footer className="site-footer">
    <div className="footer-inner">
      <div className="footer-brand">
        <a className="brand" href={href.home()}><BinMark size={24} /><span>ensemble<b>LP</b></span></a>
        <p>Precommitted five-bin occupancy forecasts, bounded scoring and deterministic five-range allocation on a Uniswap v4 hook.</p>
        <p className="mono-value">{PROJECT_ID} · {EVENT} · {TRACK}</p>
      </div>
      <nav aria-label="Site"><h2>Site</h2><ul>
        <li><a href={href.live()}>Live epoch</a></li>
        <li><a href={href.section('how')}>How it works</a></li>
        <li><a href={href.studio()}>Forecast studio</a></li>
        <li><a href={href.deployments()}>On-chain deployments</a></li>
        <li><a href={href.research()}>Research</a></li>
        <li><a href={href.section('boundaries')}>Boundaries</a></li>
      </ul></nav>
      <nav aria-label="Documentation"><h2>Docs</h2><ul>
        <li><ExternalLink href={DOCS.judgeGuide}>Judge guide</ExternalLink></li>
        <li><ExternalLink href={DOCS.liveSystem}>Live system</ExternalLink></li>
        <li><ExternalLink href={DOCS.readme}>README</ExternalLink></li>
        <li><ExternalLink href={DOCS.math}>MATH.md</ExternalLink></li>
        <li><ExternalLink href={DOCS.testnet}>Testnet record</ExternalLink></li>
        <li><ExternalLink href={DOCS.security}>Security</ExternalLink></li>
        <li><ExternalLink href={DOCS.apiContract}>API contract</ExternalLink></li>
      </ul></nav>
      <nav aria-label="Project"><h2>Project</h2><ul>
        <li><ExternalLink href={REPO_URL}>GitHub repository</ExternalLink></li>
        <li><ExternalLink href={DOCS.license}>MIT License</ExternalLink></li>
        <li><ExternalLink href={DOCS.frontendDesign}>Frontend design brief</ExternalLink></li>
      </ul></nav>
    </div>
    <p className="footer-legal">Testnet software. Not audited. No yield, return or performance claims. MIT licensed.</p>
  </footer>;
}

function ViewFallback() {
  return <div className="view-loading" aria-live="polite"><span className="skeleton-line" /><span className="skeleton-line short" /><p className="sr-only">Loading view</p></div>;
}

/** Moves focus to the new view's heading (or the requested landing section) after a hash navigation, never on first load. */
function RouteFocus({ route, initial }: { route: Route; initial: { current: string | null } }) {
  useEffect(() => {
    const key = `${route.view}/${route.param ?? ''}`;
    const isFirst = initial.current === null || initial.current === key;
    const target = route.view === 'home' && route.param ? document.getElementById(route.param) : null;
    if (target) revealAndFocus(target);
    else if (!isFirst) {
      scrollToTop();
      document.querySelector<HTMLElement>('[data-route-heading]')?.focus({ preventScroll: true });
    }
    if (initial.current === null) initial.current = key;
    else initial.current = '';
  }, [route.view, route.param, initial]);
  return null;
}

export function Site() {
  const [queryClient] = useState(() => new QueryClient({ defaultOptions: { queries: { retry: false, refetchOnWindowFocus: false } } }));
  return <WagmiProvider config={wagmiConfig}><QueryClientProvider client={queryClient}><SiteFrame /></QueryClientProvider></WagmiProvider>;
}

function SiteFrame() {
  const route = useHashRoute();
  const initial = useRef<string | null>(null);
  useEffect(() => { document.title = TITLES[route.view]; }, [route.view]);
  return <>
    <a className="skip-link" href="#main" onClick={(event) => { event.preventDefault(); document.getElementById('main')?.focus(); }}>Skip to content</a>
    <SiteHeader route={route} />
    <main id="main" tabIndex={-1}>
      {route.view === 'home' ? <><Landing /><RouteFocus route={route} initial={initial} /></> : <Suspense fallback={<ViewFallback />}>
        {route.view === 'live' ? <LiveView initialSlug={route.param} /> : null}
        {route.view === 'studio' ? <div className="view view-studio"><Studio /></div> : null}
        {route.view === 'deployments' ? <Deployments param={route.param} /> : null}
        {route.view === 'research' ? <Research param={route.param} /> : null}
        <RouteFocus route={route} initial={initial} />
      </Suspense>}
    </main>
    <SiteFooter />
  </>;
}
