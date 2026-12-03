import { RESEARCH } from '../../data/research';
import type { ResearchData, ResearchSource } from '../../data/types';
import { InlineMarkdown } from '../ui/InlineMarkdown';
import { Chip, ExternalLink } from '../ui/primitives';

export function LinkCheckBadge({ source }: { source: ResearchSource }) {
  const check = source.linkCheck;
  if (!check) return <Chip tone="notice">Link not checked</Chip>;
  return <span className="link-check" title={check.note ?? undefined}>
    <Chip tone={check.titleMatch ? 'signal' : 'notice'}>{check.titleMatch ? 'Link verified' : 'Title mismatch'}</Chip>
    <span className="fine">HTTP {check.http}{check.note ? ' · publisher blocks scripts' : ''}</span>
  </span>;
}

export function SourceCard({ source, expanded = false }: { source: ResearchSource; expanded?: boolean }) {
  const detail = source.detail;
  return <article className={`source-card group-${source.group}`} aria-labelledby={`src-${source.id}`}>
    <header>
      <p className="source-meta"><span className="group-tag">{source.group}</span> {source.year} · {source.authors}</p>
      <h3 id={`src-${source.id}`}><ExternalLink href={source.link.url}>{source.title}</ExternalLink></h3>
      {source.note ? <p className="fine">{source.note}</p> : null}
    </header>
    <p className="source-concept"><span className="label">{source.group === 'E' ? 'Why it is not in the runtime' : 'Concept in EnsembleLP'}</span> <InlineMarkdown source={source.concept} /></p>
    <div className="source-foot">
      <LinkCheckBadge source={source} />
      <ExternalLink className="text-link source-open" href={source.link.url}>{source.link.label} <span aria-hidden="true">↗</span></ExternalLink>
    </div>
    {source.companions.length ? <p className="fine">Companion docs: {source.companions.map((companion, index) => <span key={companion.url}>{index ? ', ' : ''}<ExternalLink href={companion.url}>{companion.label}</ExternalLink>{companion.linkCheck?.titleMatch ? ' (verified)' : ''}</span>)}</p> : null}
    {detail ? <details open={expanded}>
      <summary>Paper → concept → formula → code → tests</summary>
      <dl className="source-detail">
        {detail.fields.map((field) => <div key={field.label} className={field.label === 'We do NOT claim' ? 'is-nonclaim' : undefined}>
          <dt>{field.label}</dt>
          <dd>{field.text ? <InlineMarkdown source={field.text} /> : null}{field.formula ? <pre className="formula" tabIndex={0} aria-label={`${field.label} for ${source.title}`}>{field.formula}</pre> : null}</dd>
        </div>)}
      </dl>
    </details> : null}
  </article>;
}

export function ConceptFlows({ data = RESEARCH }: { data?: ResearchData }) {
  return <div className="flows" role="table" aria-label="Concept-to-code flow from README" tabIndex={0}>
    <div className="flow-row flow-head" role="row">{data.flows.columns.map((column) => <span key={column.id} role="columnheader">{column.title}</span>)}</div>
    {data.flows.chains.map((chain) => <div className="flow-row" role="row" key={chain.map((node) => node.id).join('-')}>
      {data.flows.columns.map((column) => {
        const node = chain.find((entry) => entry.column === column.id);
        return <span key={column.id} role="cell" className={node ? `flow-node col-${column.id}` : 'flow-node is-empty'}>{node ? node.text : <span className="sr-only">none</span>}</span>;
      })}
    </div>)}
  </div>;
}
