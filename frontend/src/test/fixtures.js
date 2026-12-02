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
function preview(aggregate) {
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
    },
    initial_preview: preview(['0.10', '0.15', '0.30', '0.225', '0.225']),
    changed_preview: preview(['0.10', '0.125', '0.35', '0.20', '0.225']),
    calibration: {},
    observation_example: {},
    capabilities: [],
};
export function jsonResponse(data, status = 200) {
    return new Response(JSON.stringify(data), {
        status,
        headers: { 'Content-Type': 'application/json' },
    });
}
