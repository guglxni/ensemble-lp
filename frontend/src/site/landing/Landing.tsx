import { Hero, ProofLedger } from './Hero';
import { HowItWorks } from './HowItWorks';
import { LiveDemoCard } from './LiveDemo';
import { TechnologyStack } from './TechnologyStack';
import {
  ArchitectureSection,
  BoundariesSection,
  ClosingCta,
  EvidenceSection,
  ResearchTeaser,
  StudioStory,
  TestnetsSection,
} from './Sections';

export function Landing() {
  return (
    <div className="view view-home">
      <Hero />
      <ProofLedger />
      <HowItWorks />
      <TestnetsSection />
      <TechnologyStack />
      <ResearchTeaser />
      <section className="section" aria-labelledby="reference-title">
        <header className="section-head">
          <h2 id="reference-title">Technical reference</h2>
        </header>
        <details className="editorial-detail">
          <summary>Open-roster testnets</summary>
          <StudioStory />
        </details>
        <details className="editorial-detail">
          <summary>Verification and reproduction</summary>
          <EvidenceSection />
        </details>
        <details className="editorial-detail">
          <summary>Contract architecture</summary>
          <ArchitectureSection />
        </details>
        <details className="editorial-detail">
          <summary>Testnet boundaries</summary>
          <BoundariesSection />
        </details>
        <details className="editorial-detail">
          <summary>Service status</summary>
          <LiveDemoCard />
        </details>
      </section>
      <ClosingCta />
    </div>
  );
}
