import { ArrowDown, ArrowRight, ArrowUpRight } from 'lucide-react';
import { testnetTotals } from '../../data/deployments';
import { RESEARCH } from '../../data/research';
import { href } from '../router';
import { ForecastSurface } from './ForecastSurface';
import { TechnologyMark } from '../ui/TechnologyMark';

export function Hero() {
  return (
    <section className="hero editorial-hero" aria-labelledby="hero-title">
      <div className="editorial-copy">
        <p className="editorial-kicker">
          <TechnologyMark technology="uniswap" /> Uniswap v4 · Public testnet
        </p>
        <h1 id="hero-title" tabIndex={-1} data-route-heading>
          Liquidity,
          <br />
          <em>with foresight.</em>
        </h1>
        <p className="editorial-intro">
          EnsembleLP turns sealed forecasts into five liquidity ranges. When the epoch ends, the hook scores
          each forecast against where the pool actually spent its time.
        </p>
        <div className="editorial-actions">
          <a className="button-link primary" href={href.studio()}>
            Open forecast studio <ArrowUpRight aria-hidden="true" size={19} />
          </a>
          <a className="editorial-text-link" href={href.section('how')}>
            How it works <ArrowDown aria-hidden="true" size={17} />
          </a>
        </div>
      </div>
      <ForecastSurface />
    </section>
  );
}

export function ProofLedger() {
  const totals = testnetTotals();
  const items = [
    { value: String(totals.verifiedLanes), label: 'Verified testnet lanes', link: href.deployments() },
    {
      value: `${totals.finalized}/${totals.transactions}`,
      label: 'Finalized testnet receipts',
      link: href.deployments(),
    },
    { value: String(RESEARCH.sources.length), label: 'Research sources', link: href.research() },
  ];
  return (
    <section className="editorial-ledger" aria-label="Verifiable facts">
      <ul>
        {items.map((item) => (
          <li key={item.label}>
            <a href={item.link}>
              <span className="ledger-value">{item.value}</span>{' '}
              <span className="ledger-label">{item.label}</span>
              <ArrowRight aria-hidden="true" size={18} />
            </a>
          </li>
        ))}
      </ul>
    </section>
  );
}
