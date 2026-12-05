import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { collectV1Proof, readProof } from './sync-keepers.mjs';

test('the Ethereum proof requires matching finalized callbacks and Lasna requests', () => {
  const root = mkdtempSync(join(tmpdir(), 'ensemble-keeper-test-'));
  try {
    const source = 'ethereum-callback-proof.json';
    // Start from the archived Unichain callback shape and change the chain for this fixture.
    const state = JSON.parse(readFileSync(new URL('../../deployments/reactive/proof-uni/state.json', import.meta.url)));
    state.chainId = 11155111;
    const keeper = state.reactive.keeper;
    const events = keeper.destinationEvents.filter((event) => event.event === 'EpochKeepApplied');
    for (const event of events) event.rcRequest.destinationChainId = state.chainId;

    const verify = {
      chainId: state.chainId,
      lasnaChainId: 5318007,
      phase: 'FINALIZED',
      transactions: events.flatMap((event) => [
        { hash: event.transactionHash, blockHash: event.blockHash, stage: 'callback-' + event.action, chain: 'lane', status: 'SUCCESS', finalized: true },
        { hash: event.rcRequest.transactionHash, stage: 'callback-request', chain: 'lasna', status: 'SUCCESS', finalized: true },
      ]),
    };
    assert.deepEqual(readProof(state, null, state.chainId, source), []);
    const retain = () => writeFileSync(join(root, source), JSON.stringify({ state, verification: verify }));
    retain();
    assert.deepEqual(collectV1Proof(root), [{
      chainId: state.chainId,
      hook: state.env.LIVE_HOOK,
      epoch: state.reactive.epoch.epoch,
      closeTx: events[0].transactionHash,
      finalizeTx: events[1].transactionHash,
      attested: false,
      source,
    }]);

    verify.transactions[3].finalized = false;
    retain();
    assert.deepEqual(collectV1Proof(root), []);

    verify.transactions[3].finalized = true;
    retain();
    state.reactive.fallback = { manual: true };
    retain();
    assert.deepEqual(collectV1Proof(root), []);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});
