// Register one finalized direct CREATE from the testnet deployment script. Write one immutable file per address.
import networks from '../src/live/researchNetworks.json' with { type: 'json' };
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import {
  createPublicClient,
  decodeAbiParameters,
  encodeAbiParameters,
  http,
  isHash,
  keccak256,
} from 'viem';

const [chain, name, txHash] = process.argv.slice(2);
const artifacts = new Map([
  ['BrevisEpochReceipt', 'EpochEvidence'],
  ['EpochReplayBallot', 'EpochEvidence'],
  ['ConfidentialForecast', 'ConfidentialForecast'],
  ['TestnetTreasury', 'TestnetTreasury'],
  ['ResearchRevenue', 'ResearchRevenue'],
]);
if (!Object.hasOwn(networks, chain) || !artifacts.has(name) || !isHash(txHash ?? ''))
  throw new Error(
    'Expected supported testnet chain ID, research contract name and CREATE transaction hash.',
  );
const artifact = JSON.parse(
  readFileSync(
    new URL('../../protocol/out/' + artifacts.get(name) + '.sol/' + name + '.json', import.meta.url),
  ),
);
const client = createPublicClient({
  transport: http(networks[chain], { retryCount: 0, timeout: 10000 }),
});
const [id, tx, receipt, head] = await Promise.all([
  client.getChainId(),
  client.getTransaction({ hash: txHash }),
  client.getTransactionReceipt({ hash: txHash }),
  client.getBlock({ blockTag: 'finalized' }),
]);
if (
  id !== Number(chain) ||
  head.number < receipt.blockNumber ||
  receipt.status !== 'success' ||
  !receipt.contractAddress ||
  receipt.to
)
  throw new Error('Expected finalized direct contract creation.');
const canonical = await client.getBlock({ blockNumber: receipt.blockNumber });
if (canonical.hash !== receipt.blockHash) throw new Error('Noncanonical creation receipt.');
if (tx.to || tx.blockHash !== canonical.hash || !tx.input.startsWith(artifact.bytecode.object)) {
  throw new Error('Creation input differs from the compiled constructor.');
}
const constructor = artifact.abi.find((item) => item.type === 'constructor');
const encodedArgs = '0x' + tx.input.slice(artifact.bytecode.object.length);
const args = decodeAbiParameters(constructor.inputs, encodedArgs);
if (encodeAbiParameters(constructor.inputs, args) !== encodedArgs)
  throw new Error('Noncanonical constructor arguments.');
const constructorArguments = Object.fromEntries(
  constructor.inputs.map((input, index) => [input.name, args[index]]),
);
const address = receipt.contractAddress;
const code = await client.getCode({ address, blockNumber: head.number });
if (!code || code === '0x') throw new Error('Runtime missing.');
const expected = Buffer.from(artifact.deployedBytecode.object.slice(2), 'hex');
const actual = Buffer.from(code.slice(2), 'hex');
if (expected.length !== actual.length) throw new Error('Runtime size mismatch.');
for (const { start, length } of Object.values(
  artifact.deployedBytecode.immutableReferences ?? {},
).flat()) {
  actual.fill(0, start, start + length);
  expected.fill(0, start, start + length);
}
if (!expected.equals(actual)) throw new Error('Runtime differs outside constructor immutables.');
const field = {
  BrevisEpochReceipt: 'task',
  EpochReplayBallot: 'task',
  ConfidentialForecast: 'epochIdentity',
  TestnetTreasury: 'operator',
  ResearchRevenue: 'researchBudget',
}[name];
const binding = await client.readContract({
  address,
  abi: artifact.abi,
  functionName: field,
  blockNumber: head.number,
});
const record = {
  chainId: id,
  name,
  address,
  txHash,
  blockNumber: Number(receipt.blockNumber),
  blockHash: receipt.blockHash,
  runtimeHash: keccak256(code),
  constructorArguments,
  binding,
};
const directory = new URL('../src/data/research-contracts/', import.meta.url);
mkdirSync(directory, { recursive: true });
const path = new URL(chain + '-' + address.toLowerCase() + '.json', directory);
const encoded =
  JSON.stringify(record, (_, value) => (typeof value === 'bigint' ? value.toString() : value), 2) + '\n';
try {
  writeFileSync(path, encoded, { flag: 'wx' });
} catch (error) {
  if (error.code !== 'EEXIST' || readFileSync(path, 'utf8') !== encoded) throw error;
}
console.log(path.pathname);
