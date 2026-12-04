import { BINS } from '../types/api';
import type {
  ApiErrorEnvelope,
  CalibrationPreviewResponse,
  DemoResponse,
  ForecastPreviewResponse,
  HealthResponse,
} from '../types/api';

export class ResponseValidationError extends Error {
  readonly path: string;

  constructor(path: string, reason: string) {
    super(`Invalid server response at ${path}: ${reason}`);
    this.name = 'ResponseValidationError';
    this.path = path;
  }
}

function record(value: unknown, path: string): Record<string, unknown> {
  if (typeof value !== 'object' || value === null || Array.isArray(value)) {
    throw new ResponseValidationError(path, 'expected an object.');
  }
  return value as Record<string, unknown>;
}

function boundedString(value: unknown, path: string, maximumLength: number): string {
  if (typeof value !== 'string' || value.length === 0 || value.length > maximumLength) {
    throw new ResponseValidationError(path, `expected a nonempty string of at most ${maximumLength} characters.`);
  }
  return value;
}

function nonemptyString(value: unknown, path: string): string {
  if (typeof value !== 'string' || value.length === 0) {
    throw new ResponseValidationError(path, 'expected a nonempty string.');
  }
  return value;
}

const WAD = 10n ** 18n;
const MIN_FORECAST_PROBABILITY = 10n ** 12n;
const DECIMAL_PATTERN = /^(-?)(0|[1-9]\d*)(?:\.(\d+))?(?:[eE]([+-]?\d+))?$/;
const MAX_DECIMAL_LENGTH = 256;
const MAX_DECIMAL_EXPONENT = 1000;

interface ExactDecimal {
  coefficient: bigint;
  scale: number;
}

function decimal(value: unknown, path: string, maximumFractionalDigits: number | null = 18): ExactDecimal {
  if (typeof value !== 'string' || value.length > MAX_DECIMAL_LENGTH) {
    throw new ResponseValidationError(path, 'expected a bounded decimal string.');
  }
  const match = DECIMAL_PATTERN.exec(value);
  if (!match) throw new ResponseValidationError(path, 'expected a finite decimal string.');
  const [, sign = '', whole = '', fraction = '', exponentText = '0'] = match;
  const exponent = Number(exponentText);
  if (!Number.isSafeInteger(exponent) || Math.abs(exponent) > MAX_DECIMAL_EXPONENT) {
    throw new ResponseValidationError(path, 'decimal exponent exceeds the response bound.');
  }
  const fractionalDigits = Math.max(0, fraction.length - exponent);
  if (maximumFractionalDigits !== null && fractionalDigits > maximumFractionalDigits) {
    throw new ResponseValidationError(path, `expected at most ${maximumFractionalDigits} fractional digits.`);
  }
  let coefficient = BigInt(`${sign}${whole}${fraction}`);
  let scale = Math.max(0, fraction.length - exponent);
  if (exponent > fraction.length) {
    coefficient *= 10n ** BigInt(exponent - fraction.length);
  }
  return { coefficient, scale };
}

function wad(decimalValue: ExactDecimal): bigint {
  if (decimalValue.scale > 18) throw new Error('unreachable: decimal precision was checked');
  return decimalValue.coefficient * 10n ** BigInt(18 - decimalValue.scale);
}

export function decimalToWad(value: string): bigint {
  return wad(decimal(value, 'decimal'));
}

function bins(value: unknown, path: string): void {
  if (!Array.isArray(value) || value.length !== BINS.length) {
    throw new ResponseValidationError(path, 'expected exactly five ordered bins.');
  }
  for (const [index, bin] of BINS.entries()) {
    if (value[index] !== bin) throw new ResponseValidationError(`${path}.${index}`, `expected ${bin}.`);
  }
}

type ProbabilityDomain = 'forecast' | 'aggregate' | 'observed' | 'reference';
function probabilityVector(value: unknown, path: string, domain: ProbabilityDomain): bigint[] {
  if (!Array.isArray(value) || value.length !== BINS.length) {
    throw new ResponseValidationError(path, 'expected exactly five decimal strings.');
  }
  const amounts: bigint[] = [];
  let total = 0n;
  for (const [index, item] of value.entries()) {
    const amount = wad(decimal(item, `${path}.${index}`));
    const valid = domain === 'forecast'
      ? amount >= MIN_FORECAST_PROBABILITY && amount <= WAD
      : domain === 'observed'
        ? amount >= 0n && amount <= WAD
        : amount > 0n && amount <= WAD;
    if (!valid) throw new ResponseValidationError(`${path}.${index}`, 'probability is outside the allowed domain.');
    amounts.push(amount);
    total += amount;
  }
  if (total !== WAD) throw new ResponseValidationError(path, 'probabilities must sum exactly to 1.');
  return amounts;
}

function wadVector(value: unknown, path: string, expected: bigint[]): void {
  if (!Array.isArray(value) || value.length !== BINS.length) {
    throw new ResponseValidationError(path, 'expected exactly five WAD integer strings.');
  }
  let total = 0n;
  for (const [index, item] of value.entries()) {
    if (typeof item !== 'string' || !/^(?:0|[1-9]\d*)$/.test(item) || item.length > 19) {
      throw new ResponseValidationError(`${path}.${index}`, 'expected a nonnegative WAD integer string.');
    }
    const amount = BigInt(item);
    if (amount > WAD) throw new ResponseValidationError(`${path}.${index}`, 'WAD entry exceeds 1.');
    if (amount !== expected[index]) throw new ResponseValidationError(`${path}.${index}`, 'WAD entry does not match aggregate_q.');
    total += amount;
  }
  if (total !== WAD) throw new ResponseValidationError(path, 'WAD entries must sum exactly to 1000000000000000000.');
}

function forecastRoster(value: unknown, path: string): void {
  if (!Array.isArray(value) || value.length < 1 || value.length > 8) {
    throw new ResponseValidationError(path, 'expected between one and eight forecast rows.');
  }
  const curatorIds = new Set<string>();
  let weightTotal = 0n;
  for (const [index, item] of value.entries()) {
    const rowPath = `${path}.${index}`;
    const row = record(item, rowPath);
    const curatorId = nonemptyString(row.curator_id, `${rowPath}.curator_id`);
    if (curatorIds.has(curatorId)) throw new ResponseValidationError(`${rowPath}.curator_id`, 'expected a unique curator_id.');
    curatorIds.add(curatorId);
    probabilityVector(row.q, `${rowPath}.q`, 'forecast');
    const weight = wad(decimal(row.weight, `${rowPath}.weight`));
    if (weight <= 0n || weight > WAD) throw new ResponseValidationError(`${rowPath}.weight`, 'weight must be in (0, 1].');
    weightTotal += weight;
  }
  if (weightTotal !== WAD) throw new ResponseValidationError(path, 'forecast weights must sum exactly to 1.');
}

function executionState(value: unknown, path: string): void {
  const execution = record(value, path);
  if (execution.allocation_status !== 'NOT_ATTEMPTED') {
    throw new ResponseValidationError(`${path}.allocation_status`, 'expected NOT_ATTEMPTED.');
  }
  if (execution.transaction_hash !== null) throw new ResponseValidationError(`${path}.transaction_hash`, 'expected null.');
  if (execution.observation_status !== 'NOT_STARTED') {
    throw new ResponseValidationError(`${path}.observation_status`, 'expected NOT_STARTED.');
  }
  if (execution.economics_status !== 'UNAVAILABLE') {
    throw new ResponseValidationError(`${path}.economics_status`, 'expected UNAVAILABLE.');
  }
  if (!Array.isArray(execution.actual_positions) || execution.actual_positions.length !== 0) {
    throw new ResponseValidationError(`${path}.actual_positions`, 'expected an empty array.');
  }
  if (!Array.isArray(execution.actual_liquidity) || execution.actual_liquidity.length !== 0) {
    throw new ResponseValidationError(`${path}.actual_liquidity`, 'expected an empty array.');
  }
}

function forecastEvidence(value: unknown, path: string): void {
  const evidence = record(value, path);
  if (evidence.source !== 'SYNTHETIC') throw new ResponseValidationError(`${path}.source`, 'expected SYNTHETIC.');
  if (evidence.algorithm !== 'weighted-occupancy-v1') {
    throw new ResponseValidationError(`${path}.algorithm`, 'expected weighted-occupancy-v1.');
  }
  if (evidence.digest_algorithm !== 'SHA-256') throw new ResponseValidationError(`${path}.digest_algorithm`, 'expected SHA-256.');
  if (typeof evidence.preview_digest !== 'string' || !/^[0-9a-f]{64}$/.test(evidence.preview_digest)) {
    throw new ResponseValidationError(`${path}.preview_digest`, 'expected 64 lowercase hexadecimal characters.');
  }
  if (evidence.not_chain_commitment !== true) {
    throw new ResponseValidationError(`${path}.not_chain_commitment`, 'expected true.');
  }
  if (evidence.fixture_id !== null) boundedString(evidence.fixture_id, `${path}.fixture_id`, 128);
}

export function parseForecastPreviewResponse(value: unknown, path = 'response'): ForecastPreviewResponse {
  const body = record(value, path);
  if (body.schema_version !== 1) throw new ResponseValidationError(`${path}.schema_version`, 'expected 1.');
  if (body.status !== 'COMPUTED_SYNTHETIC_TARGET') {
    throw new ResponseValidationError(`${path}.status`, 'expected COMPUTED_SYNTHETIC_TARGET.');
  }
  bins(body.bins, `${path}.bins`);
  const aggregate = probabilityVector(body.aggregate_q, `${path}.aggregate_q`, 'aggregate');
  wadVector(body.aggregate_q_wad, `${path}.aggregate_q_wad`, aggregate);
  forecastRoster(body.forecasts, `${path}.forecasts`);
  executionState(body.execution, `${path}.execution`);
  forecastEvidence(body.evidence, `${path}.evidence`);
  boundedString(body.notice, `${path}.notice`, 2000);
  return value as ForecastPreviewResponse;
}

function demoFixture(value: unknown, path: string): void {
  const fixture = record(value, path);
  if (fixture.schema_version !== 1) throw new ResponseValidationError(`${path}.schema_version`, 'expected 1.');
  boundedString(fixture.kind, `${path}.kind`, 500);
  bins(fixture.bins, `${path}.bins`);
  probabilityVector(fixture.q_A_initial, `${path}.q_A_initial`, 'forecast');
  probabilityVector(fixture.q_A_deliberate_change, `${path}.q_A_deliberate_change`, 'forecast');
  probabilityVector(fixture.q_B, `${path}.q_B`, 'forecast');
  updatedWeights(fixture.prior_weights, `${path}.prior_weights`, 2);
  probabilityVector(fixture.observed_outcome_for_math_example, `${path}.observed_outcome_for_math_example`, 'observed');
  probabilityVector(fixture.uniform_reference, `${path}.uniform_reference`, 'reference');
  probabilityVector(fixture.ensemble_initial, `${path}.ensemble_initial`, 'aggregate');
  probabilityVector(fixture.ensemble_changed, `${path}.ensemble_changed`, 'aggregate');
  const eta = wad(decimal(fixture.eta, `${path}.eta`));
  if (eta <= 0n) throw new ResponseValidationError(`${path}.eta`, 'expected a positive decimal.');
  const tau = wad(decimal(fixture.tau, `${path}.tau`));
  if (tau < 0n || tau > WAD) throw new ResponseValidationError(`${path}.tau`, 'expected a decimal in [0, 1].');
  const lossCap = wad(decimal(fixture.loss_cap_D, `${path}.loss_cap_D`));
  if (lossCap < 0n) throw new ResponseValidationError(`${path}.loss_cap_D`, 'expected a nonnegative decimal.');
  decimalArray(fixture.scores_relative_nats, `${path}.scores_relative_nats`, 2);
  decimalArray(fixture.losses, `${path}.losses`, 2);
  updatedWeights(fixture.weights_after_round, `${path}.weights_after_round`, 2);
  boundedString(fixture.fixed_point_status, `${path}.fixed_point_status`, 1000);
}

function observationExample(value: unknown, path: string): void {
  const observation = record(value, path);
  if (observation.source !== 'SYNTHETIC') throw new ResponseValidationError(`${path}.source`, 'expected SYNTHETIC.');
  if (observation.kind !== 'MATHEMATICAL_EXAMPLE') {
    throw new ResponseValidationError(`${path}.kind`, 'expected MATHEMATICAL_EXAMPLE.');
  }
  boundedString(observation.explanation, `${path}.explanation`, 2000);
  probabilityVector(observation.observed, `${path}.observed`, 'observed');
  if (observation.protocol_observation_status !== 'NOT_STARTED') {
    throw new ResponseValidationError(`${path}.protocol_observation_status`, 'expected NOT_STARTED.');
  }
  if (observation.not_tick_time_receipt !== true) {
    throw new ResponseValidationError(`${path}.not_tick_time_receipt`, 'expected true.');
  }
}

function demoCapabilities(value: unknown, path: string): void {
  const capabilities = record(value, path);
  const local = record(capabilities.local, `${path}.local`);
  for (const key of ['forecast_preview', 'calibration_preview', 'canonical_math_fixture']) {
    if (local[key] !== true) throw new ResponseValidationError(`${path}.local.${key}`, 'expected true.');
  }
  const gates = record(capabilities.integration_gates, `${path}.integration_gates`);
  for (const key of ['v4_adapter', 'wallet_signing', 'oracle_chainlink', 'reactive', 'economics', 'chain_effects']) {
    if (gates[key] !== 'CLOSED') throw new ResponseValidationError(`${path}.integration_gates.${key}`, 'expected CLOSED.');
  }
}

export function parseDemoResponse(value: unknown): DemoResponse {
  const body = record(value, 'response');
  demoFixture(body.fixture, 'fixture');
  parseForecastPreviewResponse(body.initial_preview, 'initial_preview');
  parseForecastPreviewResponse(body.changed_preview, 'changed_preview');
  parseCalibrationPreviewResponse(body.calibration, 'calibration');
  observationExample(body.observation_example, 'observation_example');
  demoCapabilities(body.capabilities, 'capabilities');
  return value as DemoResponse;
}

function calibrationRoster(value: unknown, path: string): number {
  if (!Array.isArray(value) || value.length < 2 || value.length > 8) {
    throw new ResponseValidationError(path, 'expected between two and eight predictions.');
  }
  const curatorIds = new Set<string>();
  for (const [index, item] of value.entries()) {
    const rowPath = `${path}.${index}`;
    const row = record(item, rowPath);
    const curatorId = nonemptyString(row.curator_id, `${rowPath}.curator_id`);
    if (curatorIds.has(curatorId)) throw new ResponseValidationError(`${rowPath}.curator_id`, 'expected a unique curator_id.');
    curatorIds.add(curatorId);
    probabilityVector(row.q, `${rowPath}.q`, 'forecast');
  }
  return value.length;
}

function decimalArray(value: unknown, path: string, expectedLength: number): void {
  if (!Array.isArray(value) || value.length !== expectedLength) {
    throw new ResponseValidationError(path, `expected exactly ${expectedLength} decimal strings.`);
  }
  for (const [index, item] of value.entries()) decimal(item, `${path}.${index}`, null);
}

function updatedWeights(value: unknown, path: string, expectedLength: number): bigint[] {
  if (!Array.isArray(value) || value.length !== expectedLength) {
    throw new ResponseValidationError(path, `expected exactly ${expectedLength} decimal strings.`);
  }
  const amounts: bigint[] = [];
  let total = 0n;
  for (const [index, item] of value.entries()) {
    const amount = wad(decimal(item, `${path}.${index}`));
    if (amount <= 0n || amount > WAD) throw new ResponseValidationError(`${path}.${index}`, 'weight must be in (0, 1].');
    amounts.push(amount);
    total += amount;
  }
  if (total !== WAD) throw new ResponseValidationError(path, 'updated weights must sum exactly to 1.');
  return amounts;
}

function updatedWeightsWad(value: unknown, path: string, expected: bigint[]): void {
  if (!Array.isArray(value) || value.length !== expected.length) {
    throw new ResponseValidationError(path, `expected exactly ${expected.length} WAD integer strings.`);
  }
  let total = 0n;
  for (const [index, item] of value.entries()) {
    if (typeof item !== 'string' || !/^(?:0|[1-9]\d*)$/.test(item) || item.length > 19) {
      throw new ResponseValidationError(`${path}.${index}`, 'expected a nonnegative WAD integer string.');
    }
    const amount = BigInt(item);
    if (amount !== expected[index]) throw new ResponseValidationError(`${path}.${index}`, 'WAD entry does not match updated_weights.');
    total += amount;
  }
  if (total !== WAD) throw new ResponseValidationError(path, 'WAD entries must sum exactly to 1000000000000000000.');
}

export function parseCalibrationPreviewResponse(value: unknown, path = 'response'): CalibrationPreviewResponse {
  const body = record(value, path);
  const rosterLength = calibrationRoster(body.forecasts, `${path}.forecasts`);
  decimalArray(body.scores_relative_nats, `${path}.scores_relative_nats`, rosterLength);
  decimalArray(body.losses, `${path}.losses`, rosterLength);
  const weights = updatedWeights(body.updated_weights, `${path}.updated_weights`, rosterLength);
  updatedWeightsWad(body.updated_weights_wad, `${path}.updated_weights_wad`, weights);
  probabilityVector(body.observed, `${path}.observed`, 'observed');
  probabilityVector(body.reference, `${path}.reference`, 'reference');
  const evidence = record(body.evidence, `${path}.evidence`);
  if (evidence.source !== 'SYNTHETIC') throw new ResponseValidationError(`${path}.evidence.source`, 'expected SYNTHETIC.');
  if (evidence.algorithm !== 'relative-log-hedge-v1') {
    throw new ResponseValidationError(`${path}.evidence.algorithm`, 'expected relative-log-hedge-v1.');
  }
  return value as CalibrationPreviewResponse;
}

const ERROR_CODES = new Set([
  'INVALID_JSON',
  'INVALID_SCHEMA',
  'INVALID_FORECAST',
  'DUPLICATE_CURATOR',
  'INVALID_WEIGHT',
  'INVALID_OBSERVATION',
  'CALIBRATION_ROUNDING_FAILURE',
  'FIXTURE_NOT_FOUND',
]);

export function parseHealthResponse(value: unknown): HealthResponse {
  const body = record(value, 'response');
  const service = boundedString(body.service, 'response.service', 80);
  const version = boundedString(body.version, 'response.version', 40);
  if (body.mode !== 'SYNTHETIC_ONLY' && body.mode !== 'WALLET_DEMO') {
    throw new ResponseValidationError('response.mode', 'expected SYNTHETIC_ONLY or WALLET_DEMO.');
  }
  const mode: HealthResponse['mode'] = body.mode === 'WALLET_DEMO' ? 'WALLET_DEMO' : 'SYNTHETIC_ONLY';
  if (body.chain_effects !== false) throw new ResponseValidationError('response.chain_effects', 'expected false.');
  if (body.status !== 'ok') throw new ResponseValidationError('response.status', 'expected ok.');
  return { service, version, mode, chain_effects: false, status: 'ok' };
}

export function parseApiErrorEnvelope(value: unknown): ApiErrorEnvelope {
  const body = record(value, 'response');
  const error = record(body.error, 'error');
  const code = boundedString(error.code, 'error.code', 80);
  if (!ERROR_CODES.has(code)) throw new ResponseValidationError('error.code', 'expected a documented API error code.');
  boundedString(error.message, 'error.message', 500);
  if (!Array.isArray(error.fields) || error.fields.length > 20) {
    throw new ResponseValidationError('error.fields', 'expected at most 20 field paths.');
  }
  for (const [index, field] of error.fields.entries()) boundedString(field, `error.fields.${index}`, 160);
  return value as ApiErrorEnvelope;
}
