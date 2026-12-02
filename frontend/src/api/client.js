export class ApiError extends Error {
    code;
    fields;
    status;
    constructor(status, code, message, fields) {
        super(message.slice(0, 500));
        this.name = 'ApiError';
        this.status = status;
        this.code = code.slice(0, 80);
        this.fields = fields.slice(0, 20).map((field) => field.slice(0, 160));
    }
}
async function request(path, init) {
    const response = await fetch(path, init);
    if (!response.ok) {
        let envelope;
        try {
            const parsed = await response.json();
            if (typeof parsed === 'object' && parsed !== null && 'error' in parsed) {
                const maybe = parsed.error;
                if (typeof maybe === 'object' && maybe !== null) {
                    const record = maybe;
                    envelope = {
                        error: {
                            code: typeof record.code === 'string' ? record.code : 'HTTP_ERROR',
                            message: typeof record.message === 'string' ? record.message : 'The request was not accepted.',
                            fields: Array.isArray(record.fields) ? record.fields.filter((item) => typeof item === 'string') : [],
                        },
                    };
                }
            }
        }
        catch {
            // A non-JSON response stays a bounded generic API error.
        }
        const error = envelope?.error;
        throw new ApiError(response.status, error?.code ?? 'HTTP_ERROR', error?.message ?? `Request failed (${response.status}).`, error?.fields ?? []);
    }
    return (await response.json());
}
export function getDemo(signal) {
    return request('/api/v1/demo', signal ? { signal } : undefined);
}
export function previewForecast(input, signal) {
    return request('/api/v1/forecast/preview', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(input),
        ...(signal ? { signal } : {}),
    });
}
export function previewCalibration(input, signal) {
    return request('/api/v1/calibration/preview', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(input),
        ...(signal ? { signal } : {}),
    });
}
