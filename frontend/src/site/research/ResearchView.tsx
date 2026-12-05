import { ReplayLab } from './ReplayLab';
import { RESEARCH } from '../../data/research';
import type { ResearchData } from '../../data/types';
import { DOCS, HOSTED_DOCS } from '../config';
import { href } from '../router';
import { InlineMarkdown } from '../ui/InlineMarkdown';
import { ExternalLink } from '../ui/primitives';
import { ConceptFlows, SourceCard } from './cards';

export { ConceptFlows, LinkCheckBadge, SourceCard } from './cards';

export function ResearchView({ param, data = RESEARCH }: { param: string | null; data?: ResearchData }) {
  const group = data.groups.find((entry) => entry.id === param) ?? null;
  const sources = group ? data.sources.filter((source) => source.group === group.id) : data.sources;
  return <div className="view view-research">
    <header className="view-head">
      <p className="eyebrow">{data.sources.length} sources · {data.linkCheck.summary[0] ?? ''}</p>
      <h1 tabIndex={-1} data-route-heading>Research foundations</h1>
      <p className="lead">Explore the forecasting rules and liquidity research behind the hook. Replay a measured epoch, then follow each method from its paper to its implementation.</p>
      <a href={HOSTED_DOCS['docs/agents/NEXT-ENHANCEMENTS-CODING-GUIDE.md']}>Research methods and implementation guide ↗</a>
      {data.discipline ? <p className="discipline"><InlineMarkdown source={data.discipline} /></p> : null}
    </header>
    <ReplayLab />
    <nav className="view-tabs" aria-label="Research groups">
      <ul>
        <li><a href={href.research()} aria-current={group === null ? 'page' : undefined}>All {data.sources.length}</a></li>
        {data.groups.map((entry) => <li key={entry.id}><a href={href.research(entry.id)} aria-current={group?.id === entry.id ? 'page' : undefined}>{entry.id}. {entry.title} <span className="count">{data.sources.filter((source) => source.group === entry.id).length}</span></a></li>)}
      </ul>
    </nav>
    {data.groups.filter((entry) => !group || entry.id === group.id).map((entry) => <section key={entry.id} className="research-group" aria-labelledby={`group-${entry.id}`}>
      <h2 id={`group-${entry.id}`} className="h-block">{entry.id}. {entry.title}</h2>
      <p className="muted">{entry.scope}</p>
      <div className="source-grid">{sources.filter((source) => source.group === entry.id).map((source) => <SourceCard key={source.id} source={source} />)}</div>
    </section>)}
    <section className="block" aria-labelledby="flows-title">
      <h2 id="flows-title" className="h-block">Concept-to-code flow</h2>
      <p className="muted">Paper, formula in MATH.md, contract, evidence. Parsed from the README diagram.</p>
      <ConceptFlows data={data} />
    </section>
    <section className="block" aria-labelledby="honesty-title">
      <h2 id="honesty-title" className="h-block">Reading the evidence honestly</h2>
      <dl className="honesty">{data.honesty.map((row) => <div key={row.label}><dt>{row.label}</dt><dd>{row.meaning}</dd></div>)}</dl>
    </section>
    <section className="block" aria-labelledby="linkcheck-title">
      <h2 id="linkcheck-title" className="h-block">Link check{data.linkCheck.generated ? ` · ${data.linkCheck.generated}` : ''}</h2>
      <ul className="plain-list">{data.linkCheck.summary.map((line) => <li key={line}><InlineMarkdown source={line} /></li>)}</ul>
      <p>Full register: <ExternalLink href={DOCS.researchFoundations}>docs/RESEARCH-FOUNDATIONS.md</ExternalLink> · method and results: <ExternalLink href={DOCS.researchLinkCheck}>docs/RESEARCH-LINK-CHECK.md</ExternalLink></p>
    </section>
  </div>;
}

export default ResearchView;
