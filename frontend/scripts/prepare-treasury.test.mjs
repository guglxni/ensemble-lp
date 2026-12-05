import { equal, throws } from 'node:assert/strict';
import { test } from 'node:test';
import { encodeFunctionData, padHex, parseAbi } from 'viem';
import { prepareTransfer } from './prepare-treasury.mjs';
import { providers } from './treasury-receipt.mjs';

const address = (n) => `0x${n.toString(16).padStart(40, '0')}`;
const word = (value) => padHex(value, { size: 32 });
const origin = {
  amount: '1000000', operator: address(1), receiver: address(2), treasury: address(3),
  operation: word('0x04'), chainTimestamp: 1_800_000_000, rail: 'across',
};
const abi = parseAbi(['function deposit(bytes32,bytes32,bytes32,bytes32,uint256,uint256,uint256,bytes32,uint32,uint32,uint32,bytes)']);
const quote = (recipient) => ({
  chainId: 84532, to: providers.baseSpoke, value: '0', data: encodeFunctionData({ abi, functionName: 'deposit',
    args: [word(origin.operator), word(recipient), word(providers.baseUsdc), word(providers.arbUsdc),
      1000000n, 998000n, 421614n, word(address(5)), origin.chainTimestamp, origin.chainTimestamp + 60,
      origin.chainTimestamp + 30, '0x'],
  }),
});

test('direct Across quote retains exclusivity and rejects changed recipient or expired terms', () => {
  const intent = prepareTransfer({ ...origin, quote: quote(origin.receiver) });
  equal(intent.to, origin.treasury);
  equal(intent.minimumReceived, '998000');
  equal(intent.exclusivityDeadline, origin.chainTimestamp + 30);
  throws(() => prepareTransfer({ ...origin, quote: quote(address(6)) }), /Quote terms/);
  throws(() => prepareTransfer({ ...origin, quote: quote(origin.receiver), chainTimestamp: origin.chainTimestamp + 31 }), /Quote terms/);
});

test('Circle produces only a capped unsent intent', () => {
  const intent = prepareTransfer({ ...origin, rail: 'circle', maxFee: '1000' });
  equal(intent.minimumReceived, '999000');
  throws(() => prepareTransfer({ ...origin, rail: 'circle', maxFee: '1000000' }), /fee bound/);
});
