import { DEPLOYMENTS } from '../../data/deployments';
import { RESEARCH } from '../../data/research';
import { STATUS } from '../../data/status';
import { formatInteger } from '../../lib/format';
import { formatUnixUtc } from '../../lib/format';
import { OPEN_LANES } from '../../live/addresses';
import { DOCS, PROJECT_ID, REPO_URL } from '../config';
import { href } from '../router';
import { DeploymentsOverview } from '../deployments/Overview';
import { ConceptFlows, SourceCard } from '../research/cards';
import { InlineMarkdown } from '../ui/InlineMarkdown';
import { ExternalLink, SectionHead } from '../ui/primitives';

// The deliberate example from DESIGN.md §2: only Alice's vector changes.
export const STORY = {
  aliceBefore: ['0.10', '0.20', '0.40', '0.20', '0.10'],
  aliceAfter: ['0.10', '0.15', '0.50', '0.15', '0.10'],
  bob: ['0.10', '0.10', '0.20', '0.25', '0.35'],
  targetBefore: ['0.10', '0.15', '0.30', '0.225', '0.225'],
  targetAfter: ['0.10', '0.125', '0.35', '0.20', '0.225'],
} as const;

export function StudioStory() {
  return <section className="section section-alt" aria-labelledby="studio-story">
    <SectionHead id="studio-story" eyebrow="Forecast studio · live epoch" title="Choose a chain for your forecast." lead="The studio reads the open-roster hook for the chain you select. It does not use a sample roster. Swaps count only after activate moves the epoch to ACTIVE." />
    <ul className="boundary-grid">{OPEN_LANES.map((lane) => <li key={lane.slug}>
      <h3>{lane.name}</h3>
      <p>Hook <code>{lane.hook}</code></p>
      <p>Commit until {lane.commitDeadline ? formatUnixUtc(lane.commitDeadline) : 'unread'}.</p>
      <p>Reveal until {lane.revealDeadline ? formatUnixUtc(lane.revealDeadline) : 'unread'}.</p>
    </li>)}</ul>
    <div className="cta-row"><a className="button-link primary" href={href.studio()}>Open the forecast studio</a><span className="fine">Reading chain state is the studio. A transaction is sent only after the connected wallet confirms it.</span></div>
  </section>;
}

export function TestnetsSection() {
  return <section className="section" aria-labelledby="testnets">
    <SectionHead id="testnets" eyebrow={`Testnet · ${DEPLOYMENTS.lanes.length} lanes · ${DEPLOYMENTS.lanes.reduce((sum, lane) => sum + lane.verify.total, 0)} transactions`} title={`Executed end to end on ${DEPLOYMENTS.lanes.length} public testnets.`} lead="Each lane is an independent deployment against the chain's canonical v4 PoolManager. Every number below is bundled from the retained summaries and finality checks." />
    <DeploymentsOverview data={DEPLOYMENTS} level={3} />
    <div className="cta-row"><a className="button-link primary" href={href.deployments()}>Open the deployment explorer</a><ExternalLink className="button-link quiet" href={DOCS.testnet}>docs/TESTNET.md <span aria-hidden="true">↗</span></ExternalLink></div>
  </section>;
}

export function EvidenceSection() {
  const suites = STATUS.suites;
  return <section className="section section-alt" aria-labelledby="evidence">
    <SectionHead id="evidence" eyebrow="Evidence · verify and replay" title="Two independent ways to check a run." />
    <div className="evidence-grid">
      <div className="evidence-copy">
        {STATUS.evidenceParagraphs.slice(0, 2).map((paragraph) => <p key={paragraph.slice(0, 32)}><InlineMarkdown source={paragraph} /></p>)}
        <dl className="suite-ledger">
          <div><dt>Forge tests</dt><dd>{formatInteger(suites.forge)}</dd></div>
          <div><dt>Helper tests</dt><dd>{formatInteger(suites.helper)}</dd></div>
          <div><dt>Core-demo regressions</dt><dd>{formatInteger(suites.coreDemo)}</dd></div>
          <div><dt>Vault-demo Python tests</dt><dd>{formatInteger(suites.vaultDemo)}</dd></div>
          <div><dt>Evidence mutations</dt><dd>{formatInteger(STATUS.mutations.cases)} <span className="muted">/ {STATUS.mutations.categories} categories</span></dd></div>
        </dl>
        <p className="fine">Counts are the recorded suite inventory from the README status table; run the commands in the README for current numbers.</p>
      </div>
      <div className="table-wrap" role="region" aria-label="Current status" tabIndex={0}>
        <table className="status-table">
          <caption>Current status (README)</caption>
          <thead><tr><th scope="col">Area</th><th scope="col">State</th><th scope="col">Evidence</th></tr></thead>
          <tbody>{STATUS.rows.map((row) => <tr key={row.area}><th scope="row">{row.area}</th><td><InlineMarkdown source={row.state} /></td><td><InlineMarkdown source={row.evidence} /></td></tr>)}</tbody>
        </table>
      </div>
    </div>
    <pre className="formula commands" aria-label="Verification commands" tabIndex={0}>{`python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault/evidence.json
python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault-replay/evidence.json
python3 -m tools.testnet_live.lane --lane ethereum-sepolia --verify`}</pre>
    <p className="section-foot">Read more: <ExternalLink href={DOCS.evidence}>docs/EVIDENCE.md</ExternalLink> · <ExternalLink href={DOCS.reproduce}>docs/REPRODUCE.md</ExternalLink> · <ExternalLink href={DOCS.security}>SECURITY.md</ExternalLink></p>
  </section>;
}

const FEATURED = ['A01', 'A02', 'A05', 'B08'];

export function ResearchTeaser() {
  const featured = RESEARCH.sources.filter((source) => FEATURED.includes(source.id));
  return <section className="section" aria-labelledby="research-teaser">
    <SectionHead id="research-teaser" eyebrow={`Research · ${RESEARCH.sources.length} sources in ${RESEARCH.groups.length} groups`} title="Built from the literature, bounded by it." lead="Proper scoring rules, forecast combination and Hedge decide what the protocol computes; the LP-economics papers decide what it refuses to claim." />
    <ul className="group-strip">{RESEARCH.groups.map((group) => <li key={group.id}><a href={href.research(group.id)}><span className="group-tag">{group.id}</span>{group.title}<span className="count">{RESEARCH.sources.filter((source) => source.group === group.id).length}</span></a></li>)}</ul>
    <div className="source-grid">{featured.map((source) => <SourceCard key={source.id} source={source} />)}</div>
    <h3 className="h-block">Paper → formula → contract → evidence</h3>
    <ConceptFlows />
    <div className="cta-row"><a className="button-link primary" href={href.research()}>Read all {RESEARCH.sources.length} sources</a></div>
  </section>;
}

export function ArchitectureSection() {
  return <section className="section section-alt" aria-labelledby="architecture">
    <SectionHead id="architecture" eyebrow="Architecture · narrow roles" title="Small contracts, one job each." lead="The hook is a meter, not a strategy engine. Positions, scoring and accounting live in separate contracts so a forecast score can never price a share." />
    <div className="arch" role="list" aria-label="Architecture components">
      <div className="arch-col" role="listitem">
        <p className="arch-tag">Off chain</p>
        <div className="arch-box is-offchain"><h3>Curators</h3><p>Commit, then reveal a positive five-bin vector q.</p></div>
        <div className="arch-box is-offchain"><h3>This site</h3><p>Reads the open-roster epoch on the selected testnet. A transaction is sent only after the connected wallet confirms it.</p></div>
      </div>
      <div className="arch-col" role="listitem">
        <p className="arch-tag">EnsembleLP contracts</p>
        <div className="arch-box is-core"><h3>EnsembleHook</h3><p>Epoch state, commitments, reveals, fixed pool/grid identity, occupancy and finalization. <code>afterSwap</code> only.</p></div>
        <div className="arch-box is-core"><h3>EnsembleScoring</h3><p>Occupancy-normalised relative log scores and bounded weight updates for valid reveals.</p></div>
        <div className="arch-box is-core"><h3>EnsembleRouter</h3><p>Owns direct v4 core positions; bounded unlock, settlement, collection and exit.</p></div>
        <div className="arch-box is-core is-local"><h3>EnsembleVault</h3><p>Two-token deposits, actual and benchmark share supplies, partial or full exits. Covered by local evidence, not the testnet run.</p></div>
      </div>
      <div className="arch-col" role="listitem">
        <p className="arch-tag">Uniswap v4</p>
        <div className="arch-box is-v4"><h3>PoolManager</h3><p>Canonical singleton on each testnet: the real pool, positions and swaps.</p></div>
        <div className="arch-box is-v4"><h3>Five direct positions</h3><p>Router-owned ranges on the pre-commit grid.</p></div>
      </div>
    </div>
    <p className="section-foot">Full design: <ExternalLink href={DOCS.architecture}>ARCHITECTURE.md</ExternalLink> · contract roles from the README.</p>
  </section>;
}

export function BoundariesSection() {
  const reactive = DEPLOYMENTS.reactive && DEPLOYMENTS.reactive.recognised ? DEPLOYMENTS.reactive : null;
  const items = [
    { title: 'Testnet only', body: 'No mainnet deployment. Three Sepolia-family lanes, each independent.' },
    { title: 'Mock tokens, demo marks', body: 'Demo tokens are disposable mintable mocks; price marks are owner-supplied demo inputs.' },
    { title: 'Not audited', body: 'There is no independent audit. Specification and quality/security review of the integrated Vault demo are in progress.' },
    { title: 'No yield or return claims', body: 'No APY, profit or performance figure is computed or shown. A better forecast score is not LP income.' },
    { title: 'Live epoch', body: 'The forecast studio reads the open-roster hook. It does not show a sample roster. Swaps count only after activate.' },
    { title: 'Reactive automation', body: reactive ? (reactive.callbacks.proven ? 'A Reactive callback is evidenced in the retained keeper run; delivery guarantees are not claimed.' : 'A Reactive callback closing an epoch is not proven by the retained evidence.') : 'No Reactive evidence is bundled in this build, so no automation is claimed.' },
  ];
  return <section className="section" aria-labelledby="boundaries">
    <SectionHead id="boundaries" eyebrow="Boundaries · what we do not claim" title="Honest by construction." />
    <ul className="boundary-grid">{items.map((item) => <li key={item.title}><h3>{item.title}</h3><p>{item.body}</p></li>)}</ul>
  </section>;
}

export function ClosingCta() {
  return <section className="closing" aria-labelledby="closing-title">
    <h2 id="closing-title">Edit a forecast. Then check the chain.</h2>
    <p>{PROJECT_ID} · UHI11 · Active Management and Curation</p>
    <div className="cta-row center">
      <a className="button-link primary" href={href.studio()}>Open the forecast studio</a>
      <a className="button-link" href={href.deployments()}>View on-chain deployments</a>
      <ExternalLink className="button-link quiet" href={REPO_URL}>GitHub <span aria-hidden="true">↗</span></ExternalLink>
    </div>
  </section>;
}
