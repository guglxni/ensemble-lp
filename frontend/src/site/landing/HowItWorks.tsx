import { useRef, useState, type KeyboardEvent } from 'react';
import { DEPLOYMENTS, phaseTransactions } from '../../data/deployments';
import { DOCS } from '../config';
import { BIN_LABELS, CANONICAL_AGGREGATE, LIFECYCLE, PARAMETERS, WORKED_OBSERVED, WORKED_SCORES, WORKED_WEIGHTS, type LifecycleStage } from '../lifecycle';
import { href } from '../router';
import { FiveBins, SeriesLegend, sharesOf, type BinSeries } from '../ui/charts';
import { Chip, ExternalLink, SectionHead } from '../ui/primitives';

function StageVisual({ stage }: { stage: LifecycleStage }) {
  const lane = DEPLOYMENTS.lanes[0];
  const alice = lane?.reveals.find((reveal) => reveal.curator === 'alice');
  const bob = lane?.reveals.find((reveal) => reveal.curator === 'bob');
  switch (stage.visual) {
    case 'sealed':
      return <div className="stage-visual sealed" aria-hidden="true">
        {BIN_LABELS.map((bin) => <span key={bin} className="sealed-bin"><span>{bin}</span></span>)}
        <p className="visual-caption">Only a 32-byte commitment is on chain until reveal.</p>
      </div>;
    case 'reveals': {
      const series: BinSeries[] = [
        { key: 'alice', label: 'Alice q (revealed)', values: sharesOf(alice?.q ?? []), style: 'outline', tone: 'alice' },
        { key: 'bob', label: 'Bob q (revealed)', values: sharesOf(bob?.q ?? []), style: 'outline', tone: 'bob' },
      ];
      return <div className="stage-visual">
        <FiveBins series={series} label={`Revealed forecasts on ${lane?.name ?? 'testnet'}: Alice ${alice?.q.join(', ')}; Bob ${bob?.q.join(', ')}`} />
        <SeriesLegend series={series} />
        <p className="visual-caption">Decoded from the {lane?.name} reveal transactions.</p>
      </div>;
    }
    case 'aggregate': {
      const series: BinSeries[] = [{ key: 'agg', label: 'Equal-weight pool (canonical fixture)', values: sharesOf(CANONICAL_AGGREGATE), style: 'fill', tone: 'signal' }];
      return <div className="stage-visual">
        <FiveBins series={series} label={`Canonical Alice and Bob pool: ${CANONICAL_AGGREGATE.join(', ')}`} />
        <p className="visual-caption">Canonical fixture pool <code>[{CANONICAL_AGGREGATE.join(', ')}]</code> (README).</p>
      </div>;
    }
    case 'ranges':
      return <div className="stage-visual ranges" aria-hidden="true">
        <div className="tick-axis">{BIN_LABELS.map((bin, index) => <span key={bin} className={`range range-${index}`} style={{ flexGrow: 1 }}><span>{bin}</span></span>)}</div>
        <p className="visual-caption">Five adjacent ranges on the grid fixed before commit; liquidity per range scales with its target mass.</p>
      </div>;
    case 'occupancy': {
      const seconds = lane?.epoch.elapsedSeconds ?? [];
      const total = lane?.epoch.observationSeconds ?? 0;
      const series: BinSeries[] = [{ key: 'y', label: 'Measured occupancy y', values: seconds.map((value) => (total ? value / total : 0)), style: 'fill', tone: 'signal' }];
      return <div className="stage-visual">
        <FiveBins series={series} label={`Measured elapsed seconds on ${lane?.name}: ${seconds.join(', ')} of ${total}`} />
        <p className="visual-caption">{lane?.name}: <code>elapsedSeconds = [{seconds.join(', ')}]</code>, T = {total} s.</p>
      </div>;
    }
    case 'scores':
      return <div className="stage-visual worked">
        <p className="worked-tag"><Chip tone="notice">Synthetic worked fixture</Chip></p>
        <dl className="worked-grid">
          <div><dt>y (synthetic)</dt><dd><code>[{WORKED_OBSERVED.join(', ')}]</code></dd></div>
          <div><dt>Alice S</dt><dd className="tone-alice-text">{WORKED_SCORES.alice} nats</dd></div>
          <div><dt>Bob S</dt><dd className="tone-bob-text">{WORKED_SCORES.bob} nats</dd></div>
        </dl>
        <p className="visual-caption">Relative log score measures forecast calibration, not LP return.</p>
      </div>;
    case 'weights':
      return <div className="stage-visual worked">
        <p className="worked-tag"><Chip tone="notice">Synthetic worked fixture</Chip></p>
        <div className="weight-bars" aria-hidden="true">
          {(['alice', 'bob'] as const).map((who, index) => <div key={who} className={`weight-bar tone-${who}`}>
            <span className="weight-name">{who}</span>
            <span className="weight-track"><span style={{ width: `${Number(WORKED_WEIGHTS.after[index]) * 100}%` }} /></span>
          </div>)}
        </div>
        <p className="visual-caption">Equal priors move <code>{WORKED_WEIGHTS.before.join(' / ')} → {WORKED_WEIGHTS.after.join(' / ')}</code> with <code>{PARAMETERS}</code>.</p>
      </div>;
  }
}

export function HowItWorks() {
  const [active, setActive] = useState(0);
  const tabs = useRef<Array<HTMLButtonElement | null>>([]);
  const stage = LIFECYCLE[active]!;
  const select = (index: number) => {
    const next = (index + LIFECYCLE.length) % LIFECYCLE.length;
    setActive(next);
    tabs.current[next]?.focus();
  };
  const onKey = (event: KeyboardEvent<HTMLButtonElement>) => {
    const keys: Record<string, number> = { ArrowDown: active + 1, ArrowRight: active + 1, ArrowUp: active - 1, ArrowLeft: active - 1, Home: 0, End: LIFECYCLE.length - 1 };
    const target = keys[event.key];
    if (target === undefined) return;
    event.preventDefault();
    select(target);
  };
  const lanesWithEvidence = DEPLOYMENTS.lanes.filter((lane) => phaseTransactions(lane, stage.phase).length > 0);
  const perLane = DEPLOYMENTS.lanes[0] ? phaseTransactions(DEPLOYMENTS.lanes[0], stage.phase).length : 0;
  return <section className="section" aria-labelledby="how" id="section-how">
    <SectionHead id="how" eyebrow={`Lifecycle · ${LIFECYCLE.length} steps per epoch`} title="Decide first, then let the pool answer." lead="An epoch is a precommitted experiment: forecasts are sealed before the outcome exists, the outcome is measured in tick time by the hook, and only then is influence updated." />
    <div className="stepper">
      <div className="stepper-tabs" role="tablist" aria-label="Lifecycle steps" aria-orientation="vertical">
        {LIFECYCLE.map((entry, index) => <button key={entry.id} ref={(node) => { tabs.current[index] = node; }} role="tab" id={`step-tab-${entry.id}`} aria-selected={index === active} aria-controls="step-panel" aria-describedby={`step-sum-${entry.id}`} tabIndex={index === active ? 0 : -1} onClick={() => setActive(index)} onKeyDown={onKey} className="step-tab">
          <span className="step-n" aria-hidden="true">{index + 1}</span>
          <span className="step-name" id={`step-name-${entry.id}`}>{entry.name}</span>
          <span className="step-sum" id={`step-sum-${entry.id}`} aria-hidden="true">{entry.summary}</span>
        </button>)}
      </div>
      <div className="stepper-panel" role="tabpanel" id="step-panel" aria-labelledby={`step-tab-${stage.id}`} key={stage.id}>
        <div className="panel-text">
          <h3>{active + 1}. {stage.name}</h3>
          <p>{stage.detail}</p>
          {stage.call ? <pre className="formula call" aria-label="Solidity entry point" tabIndex={0}>{stage.call}</pre> : null}
          <pre className="formula" aria-label="Formula from README" tabIndex={0}>{stage.formula.join('\n')}</pre>
          <p className="evidence-line">
            <Chip tone={lanesWithEvidence.length === DEPLOYMENTS.lanes.length ? 'signal' : 'notice'}>On {lanesWithEvidence.length}/{DEPLOYMENTS.lanes.length} testnets</Chip>
            <span>{stage.evidenceNote} · {perLane} tx per lane · <a href={href.deployments()}>see receipts</a></span>
          </p>
        </div>
        <StageVisual stage={stage} />
      </div>
    </div>
    <p className="section-foot">Formulas are quoted from the README; the derivations and the falsification plan are in <ExternalLink href={DOCS.math}>MATH.md</ExternalLink>.</p>
  </section>;
}
