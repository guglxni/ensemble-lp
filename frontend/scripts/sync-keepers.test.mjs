import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { collectV1Proof } from './sync-keepers.mjs';

test('the Ethereum proof requires matching finalized callbacks and Lasna requests', () => {
  const root = mkdtempSync(join(tmpdir(), 'ensemble-keeper-test-'));
  try {
    const run = join(root, 'proof-eth-canonical');
    mkdirSync(run);
    // Start from the archived Unichain callback shape and change the chain for this fixture.
    const state = JSON.parse(readFileSync(new URL('../../deployments/reactive/proof-uni/state.json', import.meta.url)));
    state.chainId = 11155111;
    const keeper = state.reactive.keeper;
    const events = keeper.destinationEvents.filter((event) => event.event === 'EpochKeepApplied');
    for (const event of events) event.rcRequest.destinationChainId = state.chainId;

    const writeState = () => writeFileSync(join(run, 'state.json'), JSON.stringify(state));
    const verify = {
      chainId: state.chainId,
      lasnaChainId: 5318007,
      phase: 'FINALIZED',
      transactions: events.flatMap((event) => [
        { hash: event.transactionHash, blockHash: event.blockHash, stage: 'callback-' + event.action, chain: 'lane', status: 'SUCCESS', finalized: true },
        { hash: event.rcRequest.transactionHash, stage: 'callback-request', chain: 'lasna', status: 'SUCCESS', finalized: true },
      ]),
    };
    const writeVerify = () => writeFileSync(join(run, 'verify.json'), JSON.stringify(verify));
    writeState();
    assert.deepEqual(collectV1Proof(root), []);

    writeVerify();
    assert.deepEqual(collectV1Proof(root), [{
      chainId: state.chainId,
      hook: state.env.LIVE_HOOK,
      epoch: state.reactive.epoch.epoch,
      closeTx: events[0].transactionHash,
      finalizeTx: events[1].transactionHash,
      attested: false,
      source: join('proof-eth-canonical', 'state.json'),
    }]);

    verify.transactions[3].finalized = false;
    writeVerify();
    assert.deepEqual(collectV1Proof(root), []);

    verify.transactions[3].finalized = true;
    writeVerify();
    state.reactive.fallback = { manual: true };
    writeState();
    assert.deepEqual(collectV1Proof(root), []);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});
