import { href } from '../router';
import { TechnologyMark, type Technology } from '../ui/TechnologyMark';

const studioGuide = '/docs/RESEARCH-STUDIO.md';

const groups: Array<{ title: string; entries: Array<[Technology, string, string]> }> = [
  {
    title: 'Testnet deployments and automation',
    entries: [
      ['uniswap', 'Uniswap v4', href.section('how')],
      ['ethereum', 'Ethereum Sepolia', href.deployments('ethereum-sepolia')],
      ['base', 'Base Sepolia', href.deployments('base-sepolia')],
      ['unichain', 'Unichain Sepolia', href.deployments('unichain-sepolia')],
      ['reactive', 'Reactive Network', href.deployments('reactive')],
    ],
  },
  {
    title: 'Testnet data sources',
    entries: [
      ['ink', 'Ink', href.deployments()],
      ['arbitrum', 'Arbitrum', href.deployments()],
      ['chainlink', 'Chainlink', href.deployments()],
      ['circle', 'Circle CCTP', href.deployments()],
      ['across', 'Across', href.deployments()],
      ['flaunch', 'Flaunch', href.deployments()],
    ],
  },
  {
    title: 'Experimental contracts',
    entries: [
      ['brevis', 'Brevis', studioGuide],
      ['eigenlayer', 'EigenLayer', studioGuide],
      ['fhenix', 'Fhenix', studioGuide],
    ],
  },
];

export function TechnologyStack() {
  return (
    <section className="section technology-stack" aria-labelledby="technology-heading">
      <header className="section-head">
        <h2 id="technology-heading">Networks and protocols</h2>
      </header>
      {groups.map(({ title, entries }) => (
        <section className="technology-group" aria-label={title} key={title}>
          <h3>{title}</h3>
          <ul>
            {entries.map(([technology, label, link]) => (
              <li key={technology}>
                <a href={link} data-mark={technology}>
                  <TechnologyMark technology={technology} />
                  <span>{label}</span>
                </a>
              </li>
            ))}
          </ul>
        </section>
      ))}
    </section>
  );
}
