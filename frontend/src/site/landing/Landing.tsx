import { Hero, ProofLedger } from './Hero';
import { HowItWorks } from './HowItWorks';
import { LiveDemoCard } from './LiveDemo';
import { ArchitectureSection, BoundariesSection, ClosingCta, EvidenceSection, ResearchTeaser, StudioStory, TestnetsSection } from './Sections';

export function Landing() {
  return <div className="view view-home">
    <Hero />
    <ProofLedger />
    <HowItWorks />
    <StudioStory />
    <TestnetsSection />
    <LiveDemoCard />
    <EvidenceSection />
    <ResearchTeaser />
    <ArchitectureSection />
    <BoundariesSection />
    <ClosingCta />
  </div>;
}
