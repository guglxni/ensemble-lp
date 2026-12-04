import assert from 'node:assert/strict';
import test from 'node:test';
import {
  concatHex,
  encodeAbiParameters,
  encodeEventTopics,
  padHex,
  toHex,
  zeroAddress,
  zeroHash,
} from 'viem';
import { abi, acrossDelivery, circleDelivery, providers } from './treasury-receipt.mjs';

const owner = '0x' + '11'.repeat(20);
const receiver = '0x' + '22'.repeat(20);
const treasury = '0x' + '33'.repeat(20);
const word = (address) => padHex(address, { size: 32 }).toLowerCase();
const amount = 1000000n;
const minimum = 999000n;

function log(address, name, args) {
  const fields = abi.find((item) => item.name === name).inputs.filter((input) => !input.indexed);
  const data = encodeAbiParameters(
    fields,
    fields.map((field) => args[field.name]),
  );
  const topics = encodeEventTopics({ abi, eventName: name, args });
  return { address, topics, data };
}

test('Across delivery ties the fill, USDC transfer and executed terms to the source operation', () => {
  const terms = {
    inputToken: word(providers.baseUsdc),
    outputToken: word(providers.arbUsdc),
    inputAmount: amount,
    outputAmount: minimum,
    depositId: 7n,
    fillDeadline: 10,
    exclusivityDeadline: 0,
    depositor: word(owner),
    recipient: word(receiver),
    exclusiveRelayer: zeroHash,
  };
  const source = {
    logs: [
      log(providers.baseSpoke, 'FundsDeposited', {
        ...terms,
        destinationChainId: 421614n,
        quoteTimestamp: 1,
        message: '0x',
      }),
    ],
  };
  const fill = {
    ...terms,
    repaymentChainId: 84532n,
    originChainId: 84532n,
    relayer: word(owner),
    messageHash: zeroHash,
    relayExecutionInfo: {
      updatedRecipient: word(receiver),
      updatedMessageHash: zeroHash,
      updatedOutputAmount: minimum,
      fillType: 0,
    },
  };
  const transfer = log(providers.arbUsdc, 'Transfer', { from: owner, to: receiver, value: minimum });
  const verify = (args, logs) =>
    acrossDelivery(
      source,
      { logs: [log(providers.arbSpoke, 'FilledRelay', args), ...logs] },
      { amount, minimumReceived: minimum },
      owner,
      receiver,
    );
  assert.equal(verify(fill, [transfer]).depositId, '7');
  assert.throws(() => verify({ ...fill, depositId: 8n }, [transfer]), /FilledRelay/);
  assert.throws(() => verify(fill, []), /Transfer/);
  assert.throws(
    () =>
      verify(
        { ...fill, relayExecutionInfo: { ...fill.relayExecutionInfo, updatedRecipient: word(owner) } },
        [transfer],
      ),
    /terms/,
  );
});

test('Circle delivery ties the completed attestation and exact recipient mint to a finalized message', async (t) => {
  const nonce = word('0xaf');
  const u32 = (n) => toHex(n, { size: 4 });
  const u256 = (n) => toHex(n, { size: 32 });
  const body = concatHex([
    u32(1),
    word(providers.baseUsdc),
    word(receiver),
    u256(amount),
    word(treasury),
    u256(amount - minimum),
    u256(500n),
    u256(0n),
  ]);
  const header = concatHex([
    u32(1),
    u32(6),
    u32(3),
    nonce,
    word(providers.messenger),
    word(providers.messenger),
    zeroHash,
    u32(2000),
    u32(2000),
  ]);
  const message = concatHex([header, body]);
  const original = concatHex([
    u32(1),
    u32(6),
    u32(3),
    zeroHash,
    word(providers.messenger),
    word(providers.messenger),
    zeroHash,
    u32(2000),
    u32(0),
    u32(1),
    word(providers.baseUsdc),
    word(receiver),
    u256(amount),
    word(treasury),
    u256(amount - minimum),
    u256(0n),
    u256(0n),
  ]);
  t.mock.method(globalThis, 'fetch', async () =>
    Response.json({ messages: [{ status: 'complete', message }] }),
  );
  const source = {
    transactionHash: zeroHash,
    logs: [
      log(providers.messenger, 'DepositForBurn', {
        burnToken: providers.baseUsdc,
        amount,
        depositor: treasury,
        mintRecipient: word(receiver),
        destinationDomain: 3,
        destinationTokenMessenger: word(providers.messenger),
        destinationCaller: zeroHash,
        maxFee: amount - minimum,
        minFinalityThreshold: 2000,
        hookData: '0x',
      }),
      log(providers.transmitter, 'MessageSent', { message: original }),
    ],
  };
  const received = log(providers.transmitter, 'MessageReceived', {
    caller: owner,
    sourceDomain: 6,
    nonce,
    sender: word(providers.messenger),
    finalityThresholdExecuted: 2000,
    messageBody: body,
  });
  const minted = log(providers.arbUsdc, 'Transfer', {
    from: zeroAddress,
    to: receiver,
    value: amount - 500n,
  });
  const verify = (logs) =>
    circleDelivery(source, { logs }, { amount, minimumReceived: minimum }, treasury, receiver);
  assert.equal((await verify([received, minted])).receivedUnits, '999500');
  await assert.rejects(verify([received]), /Transfer/);
  await assert.rejects(verify([minted]), /MessageReceived/);
  await assert.rejects(verify([received, minted, minted]), /Transfer/);
});
