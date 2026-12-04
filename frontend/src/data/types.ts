export type ContractKind = 'core' | 'helper' | 'v4' | 'mock-token' | 'library';

export interface LaneTransaction {
  index: number;
  stage: string;
  label: string;
  phase: string;
  hash: string;
  block: number;
  gasUsed: number;
  status: string;
  finalized: boolean;
}

export interface SourceFile {
  path: string;
  sha256: string;
}

export interface LaneDeployment {
  lane: string;
  name: string;
  short: string;
  chainId: number;
  explorer: string;
  mode: string;
  schema: string;
  poolId: string;
  poolManager: string;
  hook: { address: string; low14Bits: string; afterSwapOnly: boolean; salt: string; attempts: number; factory: string };
  contracts: Array<{ name: string; role: string; kind: ContractKind; address: string }>;
  roles: Array<{ role: string; address: string }>;
  epoch: {
    epoch: number;
    phase: string;
    openedAt: number;
    commitDeadline: number;
    revealDeadline: number;
    observationStartedAt: number;
    observationEndsAt: number;
    observationSeconds: number;
    elapsedSeconds: number[];
    swapCount: number;
    startingTick: number;
    lastTick: number;
    finalizeReason: number;
    finalizeReasonName: string | null;
    configHash: string;
    gridHash: string;
    rosterHash: string;
    policyDigest: string;
  };
  allocation: { activeSetHash: string; evidenceHash: string };
  reveals: Array<{ curator: string; address: string; tx: string; qWad: string[]; q: string[] }>;
  verify: { phase: string; allFinalized: boolean; finalizedHead: number; finalizedCount: number; successCount: number; total: number };
  totals: { transactions: number; gasUsed: number; firstBlock: number; lastBlock: number };
  transactions: LaneTransaction[];
  publicDemo: PublicDemo | null;
  sources: SourceFile[];
}

export interface PublicDemo {
  publicSwapRouter: string;
  hook: string;
  router: string;
  poolId: string;
  token0: string;
  token1: string;
  epoch: number;
  openedAt: number;
  observationEndsAt: number;
  fixedCloseCap: number;
  faucet: { mint: string; maxPerCallWei: string | null };
  notes: string | null;
}

export interface ReactiveTransaction {
  index: number;
  stage: string;
  label: string;
  chain: 'lane' | 'lasna';
  manualFallback: boolean;
  hash: string;
  block: number | null;
  gasUsed: number | null;
  status: string | null;
  finalized: boolean;
}

export interface ReactiveEvidence {
  recognised: true;
  schema: string;
  lane: string;
  laneChainId: number;
  lasnaChainId: number;
  explorers: { lane: string; lasna: string };
  issue: string | null;
  hook: string;
  poolId: string;
  epoch: { epoch: number; configHash: string | null; observationStartedAt: number | null; observationEndsAt: number | null; finalPhase: string | null };
  rc: { address: string; transaction: string; block: number } | null;
  adapter: { address: string; transaction: string; block: number } | null;
  network: { callbackProxy: string; system: string; cronEmitter: string; cron100Topic0: string } | null;
  parameters: { callbackSignature: string; callbackSelector: string; callbackGasLimit: number; maxRequests: number } | null;
  armed: { rcSubscribed: string | null; rcCallback: string | null; adapterCallbackSender: string | null; adapterServiceProvider: string | null };
  final: { subscribed: string | null; remainingRequests: string | null; paused: { transaction: string; block: number } | null };
  callbacks: {
    requested: number;
    destinationEvents: Array<{ event: string; kind: string | null; requestKey: string | null; transaction: string | null; block: number | null; gasUsed: number | null }>;
    applied: number;
    proven: boolean;
  };
  manualFallback: string[];
  monitor: { note: string | null; runs: Array<{ kind: string; verdict: string }> } | null;
  verify: { phase: string | null; allFinalized: boolean; finalizedCount: number; total: number } | null;
  finding: {
    summary: string;
    expected: { opCode: number; topic1: number; dataLength: number };
    ticks: Array<{ cronTransaction: string; cronBlock: number; reactiveTransaction: string; reactiveGasUsed: number; opCode: number; topic1: string; dataLength: number; outcome: string }>;
    document: string | null;
  } | null;
  transactions: ReactiveTransaction[];
  sources: SourceFile[];
}

export interface UnrecognisedReactiveEvidence {
  recognised: false;
  schema: string;
  sources: SourceFile[];
}

export interface DeploymentsData {
  schema: string;
  generatedBy: string;
  phases: Array<{ id: string; label: string }>;
  lanes: LaneDeployment[];
  reactive: ReactiveEvidence | UnrecognisedReactiveEvidence | null;
}

export interface LinkCheck {
  method: string;
  http: string;
  observedTitle: string;
  year: string | null;
  titleMatch: boolean;
  note: string | null;
}

export interface ResearchSource {
  id: string;
  group: string;
  title: string;
  note: string | null;
  authors: string;
  year: string;
  link: { label: string; url: string };
  concept: string;
  linkCheck: LinkCheck | null;
  companions: Array<{ label: string; url: string; linkCheck: LinkCheck | null }>;
  detail: { heading: string; fields: Array<{ label: string; text: string; formula: string | null }> } | null;
}

export interface ResearchData {
  groups: Array<{ id: string; title: string; scope: string }>;
  sources: ResearchSource[];
  flows: { columns: Array<{ id: string; title: string }>; chains: Array<Array<{ id: string; column: string; text: string }>> };
  honesty: Array<{ label: string; meaning: string }>;
  discipline: string | null;
  linkCheck: { generated: string | null; summary: string[] };
}

export interface StatusData {
  rows: Array<{ area: string; state: string; evidence: string }>;
  suites: { forge: number; helper: number; coreDemo: number; vaultDemo: number };
  mutations: { cases: number; categories: number };
  testnetBoundaries: string | null;
  evidenceParagraphs: string[];
  facts: Array<{ label: string; value: string }>;
}
