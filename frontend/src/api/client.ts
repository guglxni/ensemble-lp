import type {
  ApiErrorEnvelope,
  CalibrationPreviewRequest,
  CalibrationPreviewResponse,
  DemoResponse,
  ForecastPreviewRequest,
  ForecastPreviewResponse,
  HealthResponse,
} from '../types/api';
import {
  parseApiErrorEnvelope,
  parseCalibrationPreviewResponse,
  parseDemoResponse,
  parseForecastPreviewResponse,
  parseHealthResponse,
  ResponseValidationError,
} from './parsers';

export class ApiError extends Error {
  readonly code: string;
  readonly fields: string[];
  readonly status: number;

  constructor(status: number, code: string, message: string, fields: string[]) {
    super(message.slice(0, 500));
    this.name = 'ApiError';
    this.status = status;
    this.code = code.slice(0, 80);
    this.fields = fields.slice(0, 20).map((field) => field.slice(0, 160));
  }
}

async function request<T>(path: string, parse: (value: unknown) => T, init?: RequestInit): Promise<T> {
  const response = await fetch(path, init);
  if (!response.ok) {
    let envelope: ApiErrorEnvelope | undefined;
    try {
      envelope = parseApiErrorEnvelope(await response.json());
    } catch {
      // A malformed error response stays a bounded generic API error.
    }
    const error = envelope?.error;
    throw new ApiError(response.status, error?.code ?? 'HTTP_ERROR', error?.message ?? `Request failed (${response.status}).`, error?.fields ?? []);
  }
  let body: unknown;
  try {
    body = await response.json();
  } catch {
    throw new ApiError(response.status, 'INVALID_RESPONSE', 'Invalid server response: expected valid JSON.', []);
  }
  try {
    return parse(body);
  } catch (reason: unknown) {
    if (reason instanceof ResponseValidationError) {
      throw new ApiError(response.status, 'INVALID_RESPONSE', reason.message, [reason.path]);
    }
    throw reason;
  }
}

export function getHealth(signal?: AbortSignal): Promise<HealthResponse> {
  return request('/api/v1/health', parseHealthResponse, signal ? { signal } : undefined);
}
export function getDemo(signal?: AbortSignal): Promise<DemoResponse> {
  return request('/api/v1/demo', parseDemoResponse, signal ? { signal } : undefined);
}
export function previewForecast(input: ForecastPreviewRequest, signal?: AbortSignal): Promise<ForecastPreviewResponse> {
  return request('/api/v1/forecast/preview', parseForecastPreviewResponse, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(input),
    ...(signal ? { signal } : {}),
  });
}
export function previewCalibration(input: CalibrationPreviewRequest, signal?: AbortSignal): Promise<CalibrationPreviewResponse> {
  return request('/api/v1/calibration/preview', parseCalibrationPreviewResponse, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(input),
    ...(signal ? { signal } : {}),
  });
}
