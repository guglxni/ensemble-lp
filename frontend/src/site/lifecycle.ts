// Lifecycle copy for the "How it works" stepper. Every formula and fixture number below is quoted from README.md
// (Architecture and Research foundations); lifecycle.test.ts fails if one stops appearing there verbatim.

export type StageVisual = 'sealed' | 'reveals' | 'aggregate' | 'ranges' | 'occupancy' | 'scores' | 'weights';

export interface LifecycleStage {
  id: string;
  name: string;
  summary: string;
  detail: string;
  formula: string[];
  /** Solidity entry point quoted from protocol/src/EnsembleEpochController.sol, when the stage is a curator call. */
  call?: string;
  /** Testnet phase id in deployments.json whose transactions evidence this stage. */
  phase: string;
  visual: StageVisual;
  evidenceNote: string;
}

export const CANONICAL_AGGREGATE = ['0.10', '0.15', '0.30', '0.225', '0.225'] as const;
export const WORKED_OBSERVED = ['0.05', '0.15', '0.40', '0.25', '0.15'] as const;
export const WORKED_SCORES = { alice: '0.13863', bob: '0.00110' } as const;
export const WORKED_WEIGHTS = { before: ['0.5', '0.5'], after: ['0.50681', '0.49319'] } as const;
export const PARAMETERS = 'eta = 0.2,  tau = 0.01,  D = 2';

export const LIFECYCLE: LifecycleStage[] = [
  {
    id: 'commit',
    name: 'Commit',
    summary: 'Each curator seals a five-bin forecast before the outcome exists.',
    detail: 'A commitment binds the forecast to the chain, pool, epoch, grid, roster and curator before the outcome is known. Every bin must stay positive so the log score is finite.',
    formula: ['q_c,k ≥ 1e-6 (Q_MIN_WAD),  Σ_k q_c,k = 1e18'],
    call: 'function commit(bytes32 commitment) external',
    phase: 'commit',
    visual: 'sealed',
    evidenceNote: 'Curator A and Curator B commit transactions',
  },
  {
    id: 'reveal',
    name: 'Reveal',
    summary: 'Curators open their commitments; only valid reveals join the cohort.',
    detail: 'A reveal publishes the exact WAD vector and salt. Invalid or late reveals keep their stored weight and receive no score; with no valid reveal there is no aggregate and no scored epoch.',
    formula: ['q_c,k ≥ 1e-6 (Q_MIN_WAD),  Σ_k q_c,k = 1e18'],
    call: 'function reveal(uint256[5] memory qWad, bytes32 salt) external',
    phase: 'reveal',
    visual: 'reveals',
    evidenceNote: 'Reveal phase start plus both reveals; the vectors shown are decoded from the retained broadcasts',
  },
  {
    id: 'aggregate',
    name: 'Aggregate',
    summary: 'Valid reveals are pooled with their stored influence weights.',
    detail: 'A linear opinion pool over the valid set S. Integer largest-remainder apportionment makes the aggregate sum to exactly one WAD, with ties broken by roster index.',
    formula: ['W_S = Σ P[i]                         for i in S', 'q̄_k = Σ (P[i] / W_S) · q[i,k]        for i in S'],
    phase: 'aggregate',
    visual: 'aggregate',
    evidenceNote: 'Lock valid cohort',
  },
  {
    id: 'allocate',
    name: 'Allocate five ranges',
    summary: 'The target becomes five router-owned concentrated-liquidity positions.',
    detail: 'The five ranges share the grid fixed before commit. The planner uses the pinned v4 amount routines and fits a maximal integer lambda; an infeasible or unaffordable plan reverts atomically and no observation starts.',
    formula: ['L_i(lambda) = floor(LProbe_i · lambdaWad · qWad_i / 1e36)'],
    phase: 'allocate',
    visual: 'ranges',
    evidenceNote: 'Apply five-range allocation',
  },
  {
    id: 'observe',
    name: 'Observe tick time',
    summary: 'The afterSwap hook credits elapsed seconds to the bin of the previous tick.',
    detail: 'Observation starts only after a successful allocation. Close flushes the last interval once to the exclusive end; setup, commit and reveal time never enter y.',
    formula: ['T   = observationEndsAt - observationStartedAt > 0', 'y_k = elapsedSeconds_k / T'],
    phase: 'observe',
    visual: 'occupancy',
    evidenceNote: 'Two observed swaps and the flush at the exclusive end',
  },
  {
    id: 'score',
    name: 'Score',
    summary: 'Each valid forecast earns a relative log score against the measured time.',
    detail: 'The score is computed against the declared reference q0 and clipped to a bounded loss. It measures calibration, not LP return.',
    formula: ['S_c = Σ_k y_k · ln(q_c,k / q0,k)', 'loss_c = clip(-S_c, -D, D)'],
    phase: 'score',
    visual: 'scores',
    evidenceNote: 'Score epoch, update weights',
  },
  {
    id: 'update',
    name: 'Update weights',
    summary: 'A bounded Hedge-style update moves influence for the next epoch.',
    detail: 'Valid members are normalised within their pre-existing valid-set weight; missing members keep their exact stored weight. One bad epoch cannot erase a curator.',
    formula: ['B_c = (1 - tau) · P_c · exp(-eta · loss_c) + tau · P_c', "P'_c   = B_c · W_S / Σ_{j in S} B_j"],
    phase: 'score',
    visual: 'weights',
    evidenceNote: 'Same finalize transaction as scoring',
  },
];

export const BIN_LABELS = ['far-below', 'below', 'center', 'above', 'far-above'] as const;
