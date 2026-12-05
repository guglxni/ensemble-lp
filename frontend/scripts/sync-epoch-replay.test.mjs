import { readFileSync, readdirSync } from 'node:fs';
import { deepStrictEqual, equal, throws } from 'node:assert/strict';
import { test } from 'node:test';
import { buildEpochReplay, buildReplayCorpus } from './sync-epoch-replay.mjs';

const read = (file) => JSON.parse(readFileSync(new URL(file, import.meta.url), 'utf8'));
const { lanes } = read('../src/data/deployments.json');
const fixture = (lane) => {
  const dir = `../../deployments/${lane.lane}/live/`;
  return {
    verification: read(`${dir}verify.json`),
    receipts: readdirSync(new URL(`${dir}broadcast`, import.meta.url))
      .flatMap((file) => read(`${dir}broadcast/${file}`).receipts),
  };
};

test('all recorded epochs reproduce dwell intervals without assuming return data', () => {
  const { epochs } = buildReplayCorpus();
  equal(epochs.length, lanes.length);
  for (const epoch of epochs) {
    const lane = lanes.find((item) => item.lane === epoch.lane);
    deepStrictEqual(epoch.elapsedSeconds, lane.epoch.elapsedSeconds);
    equal(epoch.swaps.length, lane.epoch.swapCount);
    equal(epoch.finalityObservedAt, null);
    equal(epoch.costs.realizedReturn, null);
  }
  const unichain = epochs.find((epoch) => epoch.lane === 'unichain-sepolia');
  equal(unichain.costs.receiptCount, 8);
  equal(unichain.costs.expectedReceipts, 17);
});

test('duplicate archives and an observation receipt from a different block fail closed', () => {
  const lane = lanes[0];
  const { verification, receipts } = fixture(lane);
  throws(() => buildEpochReplay(lane, verification, [...receipts, receipts[0]]), /Duplicate archived receipt/);
  const swap = lane.transactions.find((tx) => tx.stage === 'swap-one');
  const damaged = receipts.map((r) => r.transactionHash === swap.hash ? { ...r, blockHash: '0x' } : r);
  throws(() => buildEpochReplay(lane, verification, damaged), /mismatched observation receipt/);
});
