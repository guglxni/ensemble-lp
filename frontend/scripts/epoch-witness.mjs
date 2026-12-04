// Recompute one scoped epoch claim from a retained raw receipt, optionally checked against finalized RPC.
import networks from '../src/live/researchNetworks.json' with { type: 'json' };
import { readFileSync } from 'node:fs';
import {
  createPublicClient,
  decodeEventLog,
  encodeAbiParameters,
  encodeEventTopics,
  http,
  keccak256,
  parseAbi,
  parseAbiParameters,
} from 'viem';

const read = (path) => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const args = process.argv.slice(2);
const data = read('../src/data/deployments.json');
const lane = data.lanes.find((item) => item.lane === args[0]);
if (!lane || args.length > 2 || (args[1] && args[1] !== '--live'))
  throw new Error('Usage: node scripts/epoch-witness.mjs <lane slug> [--live]');
const abi = parseAbi([
  'event EpochScored(bytes32 indexed poolId, uint64 indexed epoch, bytes32 priorRosterHash,bytes32 newRosterHash,bytes32 scoreSetHash,uint256[5] yWad,uint256[2] newWeights)',
]);
const file = read('../../deployments/' + lane.lane + '/live/broadcast/finalize.json');
const stage = lane.transactions.find((item) => item.stage === 'finalize');
if (file.chain !== lane.chainId || !stage?.finalized || !lane.verify.allFinalized)
  throw new Error('Unverified retained lane.');
const receipt = file.receipts.find((item) => item.transactionHash === stage.hash);
if (receipt?.status !== '0x1' || Number(receipt.blockNumber) !== stage.block)
  throw new Error('Finalization receipt mismatch.');
const topic = encodeEventTopics({ abi, eventName: 'EpochScored' })[0];
const logs = receipt.logs.filter(
  (log) => log.address.toLowerCase() === lane.hook.address.toLowerCase() && log.topics[0] === topic,
);
if (logs.length !== 1) throw new Error('Expected one score event.');
const [log] = logs;
if (log.removed || log.blockHash !== receipt.blockHash || log.transactionHash !== stage.hash)
  throw new Error('Orphaned score event.');
const { args: score } = decodeEventLog({ abi, data: log.data, topics: log.topics });
if (score.epoch !== BigInt(lane.epoch.epoch) || score.poolId !== lane.poolId)
  throw new Error('Score event identity mismatch.');
if (args[1] === '--live') {
  if (!Object.hasOwn(networks, lane.chainId)) throw new Error('Unsupported witness chain.');
  // The Ethereum browser RPC requires authentication for historical state reads.
  const rpc = lane.chainId === 11155111 ? 'https://sepolia.gateway.tenderly.co' : networks[lane.chainId];
  const client = createPublicClient({
    transport: http(rpc, { timeout: 8000, retryCount: 0 }),
  });
  const [id, finalized, canonical, block, configHash] = await Promise.all([
    client.getChainId(),
    client.getBlock({ blockTag: 'finalized' }),
    client.getTransactionReceipt({ hash: stage.hash }),
    client.getBlock({ blockNumber: BigInt(stage.block) }),
    client.readContract({
      address: lane.hook.address,
      abi: parseAbi(['function getConfigHash(uint64) view returns (bytes32)']),
      functionName: 'getConfigHash',
      args: [score.epoch],
      blockNumber: BigInt(stage.block),
    }),
  ]);
  const match = canonical.logs.find((item) => item.logIndex === Number(log.logIndex));
  if (
    id !== lane.chainId ||
    configHash !== lane.epoch.configHash ||
    finalized.number < BigInt(stage.block) ||
    block.hash !== receipt.blockHash ||
    canonical.blockHash !== block.hash ||
    canonical.status !== 'success' ||
    match?.address.toLowerCase() !== log.address.toLowerCase() ||
    match.data !== log.data ||
    JSON.stringify(match.topics) !== JSON.stringify(log.topics)
  )
    throw new Error('Finalized RPC readback mismatch.');
}
const task = keccak256(
  encodeAbiParameters(
    parseAbiParameters('uint8,uint256,address,bytes32,uint64,bytes32,bytes32,bytes32,uint256'),
    [
      1,
      BigInt(lane.chainId),
      lane.hook.address,
      score.poolId,
      score.epoch,
      lane.epoch.configHash,
      receipt.blockHash,
      stage.hash,
      BigInt(log.logIndex),
    ],
  ),
);
// Result commits to every non-indexed field in the authenticated EpochScored event.
const result = keccak256(log.data);
console.log(
  JSON.stringify(
    {
      schema: 1,
      source: args[1] ? 'finalized-rpc' : 'retained-receipt',
      chainId: lane.chainId,
      hook: lane.hook.address,
      poolId: score.poolId,
      epoch: Number(score.epoch),
      configHash: lane.epoch.configHash,
      blockNumber: stage.block,
      blockHash: receipt.blockHash,
      transactionHash: stage.hash,
      logIndex: Number(log.logIndex),
      topic,
      task,
      result,
      circuitOutput: encodeAbiParameters(parseAbiParameters('bytes32,bytes32'), [task, result]),
    },
    null,
    2,
  ),
);
