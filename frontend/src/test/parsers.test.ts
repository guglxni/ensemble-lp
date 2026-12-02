import { describe, expect, it } from 'vitest';
import { parseApiErrorEnvelope, parseCalibrationPreviewResponse, parseDemoResponse, parseForecastPreviewResponse } from '../api/parsers';
import { DEMO } from './fixtures';

describe('response parsers', () => {
  it('validates forecast rows and preserves backend-compatible exponent strings', () => {
    const malformed = structuredClone(DEMO.changed_preview);
    malformed.forecasts[0]!.q.splice(1, 1);
    expect(() => parseForecastPreviewResponse(malformed)).toThrow(/forecasts\.0\.q/);

    const valid = structuredClone(DEMO.changed_preview);
    valid.aggregate_q = ['1e-1', '0.125', '0.35', '0.2', '0.225'];
    valid.forecasts[0]!.q = ['1e-1', '0.15', '0.50', '0.15', '0.10'];
    valid.forecasts[0]!.weight = '5e-1';
    const parsed = parseForecastPreviewResponse(valid);
    expect(parsed).toBe(valid);
    expect(parsed.aggregate_q[0]).toBe('1e-1');
    expect(parsed.forecasts[0]!.q[0]).toBe('1e-1');
    expect(parsed.forecasts[0]!.weight).toBe('5e-1');
  });

  it('accepts unrestricted forecast curator IDs while preserving identity and uniqueness', () => {
    const valid = structuredClone(DEMO.changed_preview);
    const curatorIds = ['a'.repeat(129), 'b'.repeat(4097)];
    valid.forecasts[0]!.curator_id = curatorIds[0]!;
    valid.forecasts[1]!.curator_id = curatorIds[1]!;
    const parsed = parseForecastPreviewResponse(valid);
    expect(parsed).toBe(valid);
    expect(parsed.forecasts.map((row) => row.curator_id)).toEqual(curatorIds);

    const empty = structuredClone(valid);
    empty.forecasts[0]!.curator_id = '';
    expect(() => parseForecastPreviewResponse(empty)).toThrow(/forecasts\.0\.curator_id/);

    const duplicate = structuredClone(valid);
    duplicate.forecasts[1]!.curator_id = duplicate.forecasts[0]!.curator_id;
    expect(() => parseForecastPreviewResponse(duplicate)).toThrow(/forecasts\.1\.curator_id: expected a unique curator_id/);
  });

  it('accepts unrestricted calibration curator IDs while preserving identity and uniqueness', () => {
    const valid = structuredClone(DEMO.calibration);
    const curatorIds = ['c'.repeat(129), 'd'.repeat(4097)];
    valid.forecasts[0]!.curator_id = curatorIds[0]!;
    valid.forecasts[1]!.curator_id = curatorIds[1]!;
    const parsed = parseCalibrationPreviewResponse(valid);
    expect(parsed).toBe(valid);
    expect(parsed.forecasts.map((row) => row.curator_id)).toEqual(curatorIds);

    const empty = structuredClone(valid);
    empty.forecasts[0]!.curator_id = '';
    expect(() => parseCalibrationPreviewResponse(empty)).toThrow(/forecasts\.0\.curator_id/);

    const duplicate = structuredClone(valid);
    duplicate.forecasts[1]!.curator_id = duplicate.forecasts[0]!.curator_id;
    expect(() => parseCalibrationPreviewResponse(duplicate)).toThrow(/forecasts\.1\.curator_id: expected a unique curator_id/);
  });

  it('requires calibration diagnostics and preserves their exact decimal strings', () => {
    const malformed: Record<string, unknown> = structuredClone(DEMO.calibration);
    delete malformed.updated_weights;
    expect(() => parseCalibrationPreviewResponse(malformed)).toThrow(/updated_weights/);

    const parsed = parseCalibrationPreviewResponse(DEMO.calibration);
    expect(parsed.scores_relative_nats[0]).toBe('0.1386294361119890618834464243');
    expect(parsed.losses[0]).toBe('-0.1386294361119890618834464243');
    expect(parsed.updated_weights_wad).toEqual(['500000000000000000', '500000000000000000']);
  });

  it('validates the complete demo fixture, observation, capabilities and calibration', () => {
    const missingFixtureField: Record<string, unknown> = structuredClone(DEMO);
    delete (missingFixtureField.fixture as Record<string, unknown>).eta;
    expect(() => parseDemoResponse(missingFixtureField)).toThrow(/fixture\.eta/);

    const observation = structuredClone(DEMO);
    observation.observation_example.protocol_observation_status = 'STARTED';
    expect(() => parseDemoResponse(observation)).toThrow(/observation_example\.protocol_observation_status/);

    const capabilities = structuredClone(DEMO);
    capabilities.capabilities.integration_gates.v4_adapter = 'OPEN';
    expect(() => parseDemoResponse(capabilities)).toThrow(/capabilities\.integration_gates\.v4_adapter/);

    const calibration = structuredClone(DEMO);
    calibration.calibration.evidence.source = 'LIVE_CHAIN';
    expect(() => parseDemoResponse(calibration)).toThrow(/calibration\.evidence\.source/);

    expect(parseDemoResponse(DEMO)).toBe(DEMO);
  });

  it('validates bounded error envelopes without coercing malformed fields', () => {
    const valid = { error: { code: 'INVALID_FORECAST', message: 'Invalid vector.', fields: ['forecasts.0.q'] } };
    expect(parseApiErrorEnvelope(valid)).toBe(valid);
    expect(() => parseApiErrorEnvelope({ error: { code: 'INVALID_FORECAST', message: 'Invalid vector.', fields: [0] } }))
      .toThrow(/error\.fields\.0/);
    expect(() => parseApiErrorEnvelope({ error: { code: 'UNEXPECTED_SUCCESS', message: 'Live.', fields: [] } }))
      .toThrow(/error\.code/);
  });

  it('preserves the documented calibration rounding failure envelope and rejects unknown codes', () => {
    expect(() => parseApiErrorEnvelope({
      error: { code: 'CALIBRATION_ROUNDING_FAILURE_UNKNOWN', message: 'Unknown.', fields: [] },
    })).toThrow(/error\.code/);

    const valid = {
      error: {
        code: 'CALIBRATION_ROUNDING_FAILURE',
        message: 'rounded roster weight vanished; epoch requires failure',
        fields: ['request'],
      },
    };
    expect(parseApiErrorEnvelope(valid)).toBe(valid);
  });
});
