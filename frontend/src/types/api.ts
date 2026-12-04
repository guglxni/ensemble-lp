export const BINS = ['far-below', 'below', 'center', 'above', 'far-above'] as const;
export type BinId = (typeof BINS)[number];

export interface ForecastInput {
  curator_id: string;
  q: string[];
  weight: string;
}
export interface ForecastPreviewRequest {
  schema_version: 1;
  forecasts: ForecastInput[];
}
export interface ExecutionState {
  allocation_status: 'NOT_ATTEMPTED';
  transaction_hash: null;
  observation_status: 'NOT_STARTED';
  economics_status: 'UNAVAILABLE';
  actual_positions: unknown[];
  actual_liquidity: unknown[];
}
export interface EvidenceMeta {
  source: 'SYNTHETIC';
  algorithm: string;
  digest_algorithm: 'SHA-256';
  preview_digest: string;
  not_chain_commitment: true;
  fixture_id: string | null;
}
export interface ForecastPreviewResponse {
  schema_version: 1;
  status: 'COMPUTED_SYNTHETIC_TARGET';
  bins: BinId[];
  aggregate_q: string[];
  aggregate_q_wad: string[];
  forecasts: ForecastInput[];
  execution: ExecutionState;
  evidence: EvidenceMeta;
  notice: string;
}
export interface DemoFixture {
  schema_version: 1;
  kind: string;
  bins: BinId[];
  q_A_initial: string[];
  q_A_deliberate_change: string[];
  q_B: string[];
  prior_weights: string[];
  observed_outcome_for_math_example: string[];
  eta: string;
  tau: string;
  loss_cap_D: string;
  uniform_reference: string[];
  ensemble_initial: string[];
  ensemble_changed: string[];
  scores_relative_nats: string[];
  losses: string[];
  weights_after_round: string[];
  fixed_point_status: string;
}
export interface ObservationExample {
  source: 'SYNTHETIC';
  kind: 'MATHEMATICAL_EXAMPLE';
  explanation: string;
  observed: string[];
  protocol_observation_status: 'NOT_STARTED';
  not_tick_time_receipt: true;
}
export interface DemoCapabilities {
  local: { forecast_preview: true; calibration_preview: true; canonical_math_fixture: true };
  integration_gates: {
    v4_adapter: 'CLOSED';
    wallet_signing: 'CLOSED';
    oracle_chainlink: 'CLOSED';
    reactive: 'CLOSED';
    economics: 'CLOSED';
    chain_effects: 'CLOSED';
  };
}
export interface DemoResponse {
  fixture: DemoFixture;
  initial_preview: ForecastPreviewResponse;
  changed_preview: ForecastPreviewResponse;
  calibration: CalibrationPreviewResponse;
  observation_example: ObservationExample;
  capabilities: DemoCapabilities;
}
export interface CalibrationPreviewRequest {
  schema_version: 1;
  predictions: Array<{ curator_id: string; q: string[] }>;
  observed: string[];
  reference: string[];
  prior_weights: string[];
  eta: string;
  tau: string;
  loss_cap: string;
}
export interface CalibrationPreviewResponse {
  scores_relative_nats: string[];
  losses: string[];
  updated_weights: string[];
  updated_weights_wad: string[];
  observed: string[];
  reference: string[];
  evidence: { source: 'SYNTHETIC'; algorithm: string };
  forecasts: Array<{ curator_id: string; q: string[] }>;
}
export interface HealthResponse {
  service: string;
  version: string;
  mode: 'SYNTHETIC_ONLY' | 'WALLET_DEMO';
  chain_effects: false;
  status: 'ok';
}
export interface ApiErrorEnvelope {
  error: { code: string; message: string; fields: string[] };
}
