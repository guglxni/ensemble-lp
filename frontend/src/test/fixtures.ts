const execution = {
  allocation_status: 'NOT_ATTEMPTED',
  transaction_hash: null,
  observation_status: 'NOT_STARTED',
  economics_status: 'UNAVAILABLE',
  actual_positions: [],
  actual_liquidity: [],
};
const evidence = {
  source: 'SYNTHETIC',
  algorithm: 'weighted-occupancy-v1',
  digest_algorithm: 'SHA-256',
  preview_digest: 'a'.repeat(64),
  not_chain_commitment: true,
  fixture_id: 'canonical-five-bin-v1',
};
const forecasts = [
  { curator_id: 'alice', q: ['0.10', '0.20', '0.40', '0.20', '0.10'], weight: '0.50' },
  { curator_id: 'bob', q: ['0.10', '0.10', '0.20', '0.25', '0.35'], weight: '0.50' },
];
const observed = ['0.05', '0.15', '0.40', '0.25', '0.15'];
const reference = ['0.2', '0.2', '0.2', '0.2', '0.2'];
const calibration = {
  scores_relative_nats: ['0.1386294361119890618834464243', '0.00109881990687677999876062336'],
  losses: ['-0.1386294361119890618834464243', '-0.00109881990687677999876062336'],
  updated_weights: ['0.5', '0.5'],
  updated_weights_wad: ['500000000000000000', '500000000000000000'],
  observed,
  reference,
  evidence: { source: 'SYNTHETIC', algorithm: 'relative-log-hedge-v1' },
  forecasts: forecasts.map(({ curator_id, q }) => ({ curator_id, q })),
};
function preview(aggregate: string[]) {
  return {
    schema_version: 1,
    status: 'COMPUTED_SYNTHETIC_TARGET',
    bins: ['far-below', 'below', 'center', 'above', 'far-above'],
    aggregate_q: aggregate,
    aggregate_q_wad: aggregate.map((value) => String(BigInt(value.replace('.', '').padEnd(19, '0')))),
    forecasts,
    execution,
    evidence: { ...evidence, fixture_id: null },
    notice: 'Computed synthetic target; not a transaction, position, observation or economic result.',
  };
}
export const DEMO = {
  fixture: {
    schema_version: 1,
    kind: 'synthetic mathematical fixture; not a market observation or executed transaction',
    bins: ['far-below', 'below', 'center', 'above', 'far-above'],
    q_A_initial: ['0.10', '0.20', '0.40', '0.20', '0.10'],
    q_A_deliberate_change: ['0.10', '0.15', '0.50', '0.15', '0.10'],
    q_B: ['0.10', '0.10', '0.20', '0.25', '0.35'],
    prior_weights: ['0.50', '0.50'],
    observed_outcome_for_math_example: observed,
    eta: '0.2',
    tau: '0.01',
    loss_cap_D: '2',
    uniform_reference: reference,
    ensemble_initial: ['0.10', '0.15', '0.30', '0.225', '0.225'],
    ensemble_changed: ['0.10', '0.125', '0.35', '0.20', '0.225'],
    scores_relative_nats: calibration.scores_relative_nats,
    losses: calibration.losses,
    weights_after_round: calibration.updated_weights,
    fixed_point_status: 'illustrative Decimal calculations; Solidity encoding and exact rounding are future test gates',
  },
  initial_preview: preview(['0.10', '0.15', '0.30', '0.225', '0.225']),
  changed_preview: preview(['0.10', '0.125', '0.35', '0.20', '0.225']),
  calibration,
  observation_example: {
    source: 'SYNTHETIC',
    kind: 'MATHEMATICAL_EXAMPLE',
    explanation: 'Illustrative synthetic outcome for local mathematics only; not a protocol observation or tick-time receipt.',
    observed,
    protocol_observation_status: 'NOT_STARTED',
    not_tick_time_receipt: true,
  },
  capabilities: {
    local: { forecast_preview: true, calibration_preview: true, canonical_math_fixture: true },
    integration_gates: {
      v4_adapter: 'CLOSED',
      wallet_signing: 'CLOSED',
      oracle_chainlink: 'CLOSED',
      reactive: 'CLOSED',
      economics: 'CLOSED',
      chain_effects: 'CLOSED',
    },
  },
};

export function jsonResponse(data: unknown, status = 200): Response {
  return new Response(JSON.stringify(data), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}
