// Reconcile one registered treasury operation against finalized Base and Arbitrum receipts.
import networks from '../src/live/researchNetworks.json' with { type: 'json' };
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import {
  createPublicClient,
  http,
  isAddress,
  isHash,
  isHex,
  keccak256,
  padHex,
  parseAbi,
  parseEventLogs,
  sliceHex,
  zeroAddress,
  zeroHash,
} from 'viem';

export const providers = {
  baseSpoke: '0x82B564983aE7274c86695917BBf8C99ECb6F0F8F',
  arbSpoke: '0x7E63A5f1a8F0B4d0934B2f2327DAED3F6bb2ee75',
  baseUsdc: '0x036CbD53842c5426634e7929541eC2318f3dCF7e',
  arbUsdc: '0x75faf114eafb1BDbe2F0316DF893fd58CE46AA4d',
  messenger: '0x8FE6B999Dc680CcFDD5Bf7EB0974218be2542DAA',
  transmitter: '0xE737e5cEBEEBa77EFE34D4aa090756590b1CE275',
};
export const abi = parseAbi([
  'event Initiated(bytes32 indexed operation,address indexed provider,uint256 amount,uint256 minimumReceived)',
  'event FundsDeposited(bytes32 inputToken,bytes32 outputToken,uint256 inputAmount,uint256 outputAmount,uint256 indexed destinationChainId,uint256 indexed depositId,uint32 quoteTimestamp,uint32 fillDeadline,uint32 exclusivityDeadline,bytes32 indexed depositor,bytes32 recipient,bytes32 exclusiveRelayer,bytes message)',
  'event FilledRelay(bytes32 inputToken,bytes32 outputToken,uint256 inputAmount,uint256 outputAmount,uint256 repaymentChainId,uint256 indexed originChainId,uint256 indexed depositId,uint32 fillDeadline,uint32 exclusivityDeadline,bytes32 exclusiveRelayer,bytes32 indexed relayer,bytes32 depositor,bytes32 recipient,bytes32 messageHash,(bytes32 updatedRecipient,bytes32 updatedMessageHash,uint256 updatedOutputAmount,uint8 fillType) relayExecutionInfo)',
  'event DepositForBurn(address indexed burnToken,uint256 amount,address indexed depositor,bytes32 mintRecipient,uint32 destinationDomain,bytes32 destinationTokenMessenger,bytes32 destinationCaller,uint256 maxFee,uint32 indexed minFinalityThreshold,bytes hookData)',
  'event MessageSent(bytes message)',
  'event MessageReceived(address indexed caller,uint32 sourceDomain,bytes32 indexed nonce,bytes32 sender,uint32 indexed finalityThresholdExecuted,bytes messageBody)',
  'event Transfer(address indexed from,address indexed to,uint256 value)',
  'function receiver() view returns (address)',
  'function operator() view returns (address)',
]);
const same = (a, b) => a.toLowerCase() === b.toLowerCase();
const word = (address) => padHex(address, { size: 32 }).toLowerCase();

function requireMatch(condition, message) {
  if (!condition) throw new Error(message);
}

function event(receipt, address, eventName, predicate = () => true) {
  const logs = receipt.logs.filter((log) => same(log.address, address));
  const events = parseEventLogs({ abi, logs, eventName, strict: true }).filter((log) =>
    predicate(log.args),
  );
  requireMatch(events.length === 1, 'Expected one matching ' + eventName + ' event.');
  return events[0].args;
}

async function finalizedReceipt(client, chainId, hash) {
  const [actualChain, head, receipt] = await Promise.all([
    client.getChainId(),
    client.getBlock({ blockTag: 'finalized' }),
    client.getTransactionReceipt({ hash }),
  ]);
  requireMatch(
    actualChain === chainId && receipt.status === 'success' && head.number >= receipt.blockNumber,
    'Receipt missing, failed, or awaiting finality on chain ' + chainId,
  );
  const canonical = await client.getBlock({ blockNumber: receipt.blockNumber });
  requireMatch(
    canonical.hash === receipt.blockHash && receipt.transactionHash === hash,
    'Noncanonical receipt.',
  );
  return receipt;
}

export function acrossDelivery(source, destination, initiated, operator, receiver) {
  const deposit = event(source, providers.baseSpoke, 'FundsDeposited');
  requireMatch(
    deposit.destinationChainId === 421614n &&
      deposit.inputToken === word(providers.baseUsdc) &&
      deposit.outputToken === word(providers.arbUsdc) &&
      deposit.inputAmount === initiated.amount &&
      deposit.outputAmount === initiated.minimumReceived &&
      deposit.depositor === word(operator) &&
      deposit.recipient === word(receiver) &&
      deposit.message === '0x',
    'Unexpected Across deposit.',
  );
  const fill = event(
    destination,
    providers.arbSpoke,
    'FilledRelay',
    (item) => item.originChainId === 84532n && item.depositId === deposit.depositId,
  );
  for (const field of [
    'inputToken',
    'outputToken',
    'inputAmount',
    'outputAmount',
    'depositor',
    'recipient',
    'fillDeadline',
    'exclusivityDeadline',
    'exclusiveRelayer',
  ]) {
    requireMatch(fill[field] === deposit[field], 'Across fill differs at ' + field);
  }
  const actual = fill.relayExecutionInfo;
  requireMatch(
    actual.updatedRecipient === deposit.recipient &&
      actual.updatedOutputAmount === deposit.outputAmount &&
      actual.updatedMessageHash === fill.messageHash &&
      [zeroHash, keccak256('0x')].includes(fill.messageHash),
    'Unexpected Across execution terms.',
  );
  event(
    destination,
    providers.arbUsdc,
    'Transfer',
    (args) => same(args.to, receiver) && args.value === deposit.outputAmount,
  );
  return {
    rail: 'Across',
    depositId: String(deposit.depositId),
    receivedUnits: String(deposit.outputAmount),
  };
}

export async function circleDelivery(source, destination, initiated, treasury, receiver) {
  const burn = event(source, providers.messenger, 'DepositForBurn');
  const dispatched = event(source, providers.transmitter, 'MessageSent').message;
  requireMatch(
    same(burn.burnToken, providers.baseUsdc) &&
      same(burn.depositor, treasury) &&
      burn.amount === initiated.amount &&
      burn.mintRecipient === word(receiver) &&
      burn.destinationDomain === 3 &&
      burn.destinationTokenMessenger === word(providers.messenger) &&
      burn.destinationCaller === zeroHash &&
      burn.minFinalityThreshold === 2000 &&
      burn.hookData === '0x' &&
      burn.amount - burn.maxFee === initiated.minimumReceived,
    'Unexpected Circle burn.',
  );
  const url =
    'https://iris-api-sandbox.circle.com/v2/messages/6?transactionHash=' + source.transactionHash;
  const response = await fetch(url, { signal: AbortSignal.timeout(10000) });
  requireMatch(response.ok, 'Circle message lookup unavailable.');
  const { messages } = await response.json();
  requireMatch(
    Array.isArray(messages) && messages.length === 1 && messages[0].status === 'complete',
    'A unique completed Circle attestation is required.',
  );
  const message = messages[0].message;
  requireMatch(isHex(message) && message.length >= 2 + 376 * 2, 'Truncated Circle V2 burn message.');
  // The Circle V2 header carries the source/destination domains and attested nonce. Body starts at byte 148.
  requireMatch(message.length === dispatched.length, 'Different Circle message lengths.');
  // Circle supplies nonce, executed finality, fee and expiration after dispatch.
  for (const [start, end] of [
    [0, 12],
    [44, 144],
    [148, 312],
    [376, (message.length - 2) / 2],
  ]) {
    if (end > start)
      requireMatch(
        sliceHex(dispatched, start, end) === sliceHex(message, start, end),
        'Attested immutable bytes differ from MessageSent.',
      );
  }
  const nonce = sliceHex(message, 12, 44);
  const body = sliceHex(message, 148);
  requireMatch(
    BigInt(sliceHex(message, 4, 8)) === 6n &&
      BigInt(sliceHex(message, 8, 12)) === 3n &&
      sliceHex(body, 4, 36) === word(providers.baseUsdc) &&
      sliceHex(body, 36, 68) === word(receiver) &&
      BigInt(sliceHex(body, 68, 100)) === burn.amount &&
      sliceHex(body, 100, 132) === word(treasury) &&
      BigInt(sliceHex(body, 132, 164)) === burn.maxFee,
    'Circle attestation differs from source burn.',
  );
  const delivered = event(
    destination,
    providers.transmitter,
    'MessageReceived',
    (item) => item.nonce === nonce,
  );
  requireMatch(
    delivered.sourceDomain === 6 &&
      delivered.sender === word(providers.messenger) &&
      delivered.finalityThresholdExecuted >= 2000 &&
      delivered.messageBody === body,
    'Destination Circle message mismatch.',
  );
  const amount = burn.amount - BigInt(sliceHex(body, 164, 196));
  requireMatch(amount >= initiated.minimumReceived && amount > 0n, 'Unexpected mint amount.');
  event(
    destination,
    providers.arbUsdc,
    'Transfer',
    (args) => same(args.from, zeroAddress) && same(args.to, receiver) && args.value === amount,
  );
  return { rail: 'Circle CCTP', nonce, receivedUnits: String(amount) };
}

async function main() {
  const [treasury, originHash, destinationHash] = process.argv.slice(2);
  requireMatch(
    isAddress(treasury ?? '') && isHash(originHash ?? '') && isHash(destinationHash ?? ''),
    'Usage: treasury-receipt.mjs <registered treasury address> <Base Sepolia transaction> <Arbitrum Sepolia transaction>',
  );
  const record = JSON.parse(
    readFileSync(
      new URL(
        '../src/data/research-contracts/84532-' + treasury.toLowerCase() + '.json',
        import.meta.url,
      ),
    ),
  );
  requireMatch(
    record.chainId === 84532 && same(record.address, treasury) && record.name === 'TestnetTreasury',
    'Invalid treasury registration.',
  );
  const base = createPublicClient({
    transport: http(networks[84532], { retryCount: 0, timeout: 10000 }),
  });
  const arb = createPublicClient({
    transport: http(networks[421614], { retryCount: 0, timeout: 10000 }),
  });
  const [source, destination] = await Promise.all([
    finalizedReceipt(base, 84532, originHash.toLowerCase()),
    finalizedReceipt(arb, 421614, destinationHash.toLowerCase()),
  ]);
  const query = { abi, address: treasury, blockNumber: source.blockNumber };
  const [code, operator, receiver] = await Promise.all([
    base.getCode(query),
    base.readContract({ ...query, functionName: 'operator' }),
    base.readContract({ ...query, functionName: 'receiver' }),
  ]);
  requireMatch(
    code && keccak256(code) === record.runtimeHash && same(record.binding, operator),
    'Treasury runtime or operator mismatch.',
  );
  const initiated = event(source, treasury, 'Initiated');
  let delivery;
  if (same(initiated.provider, providers.baseSpoke)) {
    delivery = acrossDelivery(source, destination, initiated, operator, receiver);
  } else {
    requireMatch(same(initiated.provider, providers.messenger), 'Unsupported treasury provider.');
    delivery = await circleDelivery(source, destination, initiated, treasury, receiver);
  }
  console.log(
    JSON.stringify(
      {
        ...delivery,
        status: 'destination-delivery-finalized',
        operation: initiated.operation,
        receiver,
        treasury,
        sentUnits: String(initiated.amount),
        originHash,
        sourceBlockHash: source.blockHash,
        destinationHash,
        destinationBlockHash: destination.blockHash,
      },
      null,
      2,
    ),
  );
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) await main();
