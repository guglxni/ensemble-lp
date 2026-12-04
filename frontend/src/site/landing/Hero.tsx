import { DEPLOYMENTS, testnetTotals } from '../../data/deployments';
import { RESEARCH } from '../../data/research';
import { STATUS } from '../../data/status';
import { formatInteger } from '../../lib/format';
import { DOCS, EVENT, PROJECT_ID, REPO_URL, TRACK, repoFile } from '../config';
import { href } from '../router';
import { OccupancyInstrument } from '../ui/charts';
import { Chip, ExternalLink } from '../ui/primitives';

export function Hero() {
  const totals = testnetTotals();
  const verified = totals.verifiedLanes === totals.lanes && totals.lanes > 0;
  return <section className="hero" aria-labelledby="hero-title">
    <div className="hero-copy">
      <p className="hero-id"><span className="project-id">{PROJECT_ID}</span><span>{EVENT} · {TRACK}</span></p>
      <h1 id="hero-title" tabIndex={-1} data-route-heading>Forecast the time.<br /><span className="h1-second">Inspect the liquidity.</span></h1>
      <p className="hero-pitch">A Uniswap v4 hook that turns curators' five-bin forecasts of where the tick will spend time into five concentrated-liquidity ranges, then scores every forecast against the time the pool actually spent.</p>
      <ul className="chip-row hero-chips" aria-label="Project status">
        <li><Chip tone={verified ? 'signal' : 'notice'}>{verified ? `Testnet verified on ${totals.lanes} chains` : `Testnet runs on ${totals.lanes} chains`}</Chip></li>
        <li><Chip tone="neutral" shape="square">MIT</Chip></li>
        <li><Chip tone="neutral" shape="diamond">Uniswap v4 hook · afterSwap only</Chip></li>
      </ul>
      <div className="cta-row">
        <a className="button-link primary" href={href.live()}>Open the live epoch</a>
        <a className="button-link" href={href.studio()}>Try the synthetic studio</a>
        <a className="button-link" href={href.deployments()}>View finalized v1 evidence</a>
        <a className="button-link" href={href.research()}>Read the research</a>
        <ExternalLink className="button-link quiet" href={REPO_URL}>GitHub repository <span aria-hidden="true">↗</span></ExternalLink>
      </div>
    </div>
    <figure className="hero-figure">
      <OccupancyInstrument lanes={DEPLOYMENTS.lanes} />
      <figcaption>Retained testnet readback, not an illustration: forecasts decoded from the reveal transactions, occupancy from the hook's final epoch state.</figcaption>
    </figure>
  </section>;
}

export function ProofLedger() {
  const totals = testnetTotals();
  const sourcesChecked = RESEARCH.sources.reduce((count, source) => count + 1 + source.companions.length, 0);
  const verifiedLinks = RESEARCH.sources.reduce((count, source) => count + (source.linkCheck?.titleMatch ? 1 : 0) + source.companions.filter((companion) => companion.linkCheck?.titleMatch).length, 0);
  const items = [
    { value: `${totals.finalized}/${totals.transactions}`, label: 'testnet receipts at or below the finalized head', source: 'deployments/*/live/verify.json', link: DOCS.deployments },
    { value: `${totals.lanes}`, label: 'canonical v4 PoolManagers, independent deployments', source: 'deployments/*/live/summary.json', link: DOCS.testnet },
    { value: formatInteger(STATUS.suites.forge), label: 'Forge tests in the recorded suite inventory', source: 'README · Current status', link: `${DOCS.readme}#current-status` },
    { value: formatInteger(STATUS.mutations.cases), label: `executed evidence mutations across ${STATUS.mutations.categories} categories`, source: 'README · Current status', link: `${DOCS.readme}#current-status` },
    { value: `${RESEARCH.sources.length}`, label: `research sources · ${verifiedLinks}/${sourcesChecked} links verified`, source: 'docs/RESEARCH-LINK-CHECK.md', link: repoFile('docs/RESEARCH-LINK-CHECK.md') },
  ];
  return <section className="ledger" aria-label="Verifiable facts">
    <ul>
      {items.map((item) => <li key={item.label}>
        <span className="ledger-value">{item.value}</span>
        <span className="ledger-label">{item.label}</span>
        <ExternalLink className="ledger-source" href={item.link}>{item.source}</ExternalLink>
      </li>)}
    </ul>
  </section>;
}
