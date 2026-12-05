import { useQuery } from '@tanstack/react-query';
import { CONTRACT_READS, RESEARCH_READS, UNREGISTERED_EXPERIMENTS } from '../../live/researchReads';
import { ExternalLink } from '../ui/primitives';
import { TechnologyMark, type Technology } from '../ui/TechnologyMark';

const sourceMarks: Record<string, Technology> = {
  'Ink Sepolia': 'ink',
  'Ink USDC': 'usdc',
  'Arbitrum Sepolia': 'arbitrum',
  'Arbitrum USDC': 'usdc',
  Chainlink: 'chainlink',
  'Circle CCTP': 'circle',
  Across: 'across',
  Flaunch: 'flaunch',
  'Brevis proof result': 'brevis',
  'EigenLayer quorum digest': 'eigenlayer',
  'Fhenix submissions': 'fhenix',
  'Canary USDC dispatched': 'usdc',
  'Research ETH forwarded': 'flaunch',
};

function Signal({ source }: { source: (typeof RESEARCH_READS)[number] }) {
  const read = useQuery({
    queryKey: ['research-signal', source.name, source.title],
    queryFn: ({ signal }) => source.run(AbortSignal.any([signal, AbortSignal.timeout(12_000)])),
    enabled: false,
    retry: false,
  });
  const mark = sourceMarks[source.name];
  return (
    <article className="signal-card">
      <span className="eyebrow technology-label">
        {mark && <TechnologyMark technology={mark} />}
        {source.name}
      </span>
      <h3>{source.title}</h3>
      <div aria-live="polite">
        {read.isFetching ? (
          <p>Reading testnet…</p>
        ) : read.isError ? (
          <p>Provider read unavailable.</p>
        ) : read.data ? (
          <>
            <strong>{read.data.value}</strong>
            <p>{read.data.detail}</p>
            <ExternalLink href={read.data.url}>Inspect source ↗</ExternalLink>
            <small>Read {new Date(read.dataUpdatedAt).toISOString()}</small>
          </>
        ) : (
          <p>Ready to read</p>
        )}
      </div>
      <button
        type="button"
        className="button-link"
        disabled={read.isFetching}
        onClick={() => void read.refetch()}
      >
        {read.dataUpdatedAt || read.isError ? 'Read again' : 'Read source'}
      </button>
    </article>
  );
}

export function ResearchSignals() {
  return (
    <section className="block" aria-labelledby="signals-heading">
      <h2 className="h-block" id="signals-heading">
        Testnet observatory
      </h2>
      <p className="muted">
        Read provider data directly from your browser. Marks, fees and launch activity are research
        observations. Wallet balances and epoch scoring use separate data.
      </p>
      <p>
        <a href="/docs/RESEARCH-STUDIO.md">Research methods and deployment records ↗</a>
      </p>
      <div className="signals-grid">
        {[...RESEARCH_READS, ...CONTRACT_READS].map((source) => (
          <Signal source={source} key={source.name + source.title} />
        ))}
      </div>
      {UNREGISTERED_EXPERIMENTS.length > 0 && (
        <details className="benchmark-details">
          <summary>Awaiting verified deployment ({UNREGISTERED_EXPERIMENTS.length})</summary>
          <ul>
            {UNREGISTERED_EXPERIMENTS.map((label) => (
              <li key={label}>{label}</li>
            ))}
          </ul>
        </details>
      )}
    </section>
  );
}
