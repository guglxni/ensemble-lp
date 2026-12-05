import networks from './researchNetworks.json';
import corpus from '../data/epoch-replay.json';
import {
  createPublicClient,
  formatUnits,
  http,
  isAddress,
  keccak256,
  parseAbi,
  type Address,
  type Hex,
} from 'viem';
import { arbitrumSepolia, baseSepolia, inkSepolia, sepolia, unichainSepolia } from 'viem/chains';

const ETH_USD = {
  address: '0x694AA1769357215DE4FAC081bf1f309aDC325306',
  decimals: 8,
  maxAge: 86400n,
} as const;
const FLAUNCH = '0xC17a8523290ea839B4C1DdeF121D8736A06F5623';
const feedAbi = parseAbi([
  'function decimals() view returns (uint8)',
  'function latestRoundData() view returns (uint80,int256,uint256,uint256,uint80)',
]);
const transferAbi = parseAbi([
  'event Transfer(address indexed from,address indexed to,uint256 indexed tokenId)',
]);
const ZERO = '0x0000000000000000000000000000000000000000';

const chains = {
  ink: [inkSepolia, networks[763373]],
  arbitrum: [arbitrumSepolia, networks[421614]],
  base: [baseSepolia, networks[84532]],
  unichain: [unichainSepolia, networks[1301]],
  ethereum: [sepolia, networks[11155111]],
} as const;

async function finalized(network: keyof typeof chains, signal: AbortSignal) {
  const [chain, url] = chains[network];
  const client = createPublicClient({
    chain,
    transport: http(url, { retryCount: 0, timeout: 7000, fetchOptions: { signal } }),
  });
  if ((await client.getChainId()) !== chain.id) throw new Error('RPC chain ID mismatch.');
  const block = await client.getBlock({ blockTag: 'finalized' });
  if (!block.hash || block.number == null) throw new Error('Finalized block unavailable.');
  return { client, block, explorer: chain.blockExplorers.default.url };
}

export interface Observation {
  value: string;
  detail: string;
  url: string;
}

export function referenceMark(
  round: readonly [bigint, bigint, bigint, bigint, bigint],
  decimals: number,
  timestamp: bigint,
  now: bigint,
  maxAge: bigint = ETH_USD.maxAge,
): string {
  const [id, price, started, updated, answered] = round;
  if (
    id === 0n ||
    price <= 0n ||
    started <= 0n ||
    started > updated ||
    updated <= 0n ||
    updated > timestamp ||
    updated > now ||
    now - updated > maxAge ||
    answered < id ||
    !Number.isInteger(decimals) ||
    decimals < 0 ||
    decimals > 18
  ) {
    throw new Error('The reference round is stale or invalid.');
  }
  return formatUnits(price, decimals);
}

async function mark(signal: AbortSignal): Promise<Observation> {
  const { client, block, explorer } = await finalized('ethereum', signal);
  const query = { address: ETH_USD.address, abi: feedAbi, blockNumber: block.number } as const;
  const [round, decimals] = await Promise.all([
    client.readContract({ ...query, functionName: 'latestRoundData' }),
    client.readContract({ ...query, functionName: 'decimals' }),
  ]);
  if (decimals !== ETH_USD.decimals) throw new Error('Unexpected reference feed precision.');
  const value = referenceMark(round, decimals, block.timestamp, BigInt(Math.floor(Date.now() / 1000)));
  return {
    value: '$' + value,
    detail: `ETH/USD · round ${round[0]} at block ${block.number} · ${new Date(Number(round[3]) * 1000).toISOString()}`,
    url: explorer + '/address/' + ETH_USD.address,
  };
}

async function archivedMark(signal: AbortSignal): Promise<Observation> {
  const anchor = corpus.epochs.find((record) => record.chainId === 11155111)?.intervals.at(-1);
  if (!anchor) throw new Error('Archived observation is unavailable.');
  const { client, block: head, explorer } = await finalized('ethereum', signal);
  const blockNumber = BigInt(anchor.block);
  if (blockNumber > head.number) throw new Error('Archived block is above the finalized head.');
  const query = { address: ETH_USD.address, abi: feedAbi, blockNumber } as const;
  const [round, decimals, canonical] = await Promise.all([
    client.readContract({ ...query, functionName: 'latestRoundData' }),
    client.readContract({ ...query, functionName: 'decimals' }),
    client.getBlock({ blockNumber }),
  ]);
  if (canonical.hash !== anchor.blockHash || decimals !== ETH_USD.decimals || canonical.timestamp < BigInt(anchor.to)) {
    throw new Error('Historical price anchor does not match the archive.');
  }
  const value = referenceMark(round, decimals, canonical.timestamp, canonical.timestamp);
  return {
    value: '$' + value,
    detail: `ETH/USD at the archived close block · round ${round[0]} · ${new Date(Number(round[3]) * 1000).toISOString()}`,
    url: explorer + '/block/' + canonical.hash,
  };
}

async function chainHead(network: 'ink' | 'arbitrum', signal: AbortSignal): Promise<Observation> {
  const { block, explorer } = await finalized(network, signal);
  return {
    value: '#' + block.number.toLocaleString('en-US'),
    detail: 'Finalized block · ' + new Date(Number(block.timestamp) * 1000).toISOString(),
    url: explorer + '/block/' + block.hash,
  };
}

const canonicalUsdc = {
  ink: '0xFabab97dCE620294D2B0b0e46C68964e326300Ac',
  arbitrum: '0x75faf114eafb1BDbe2F0316DF893fd58CE46AA4d',
} as const;
const usdcAbi = parseAbi([
  'function decimals() view returns (uint8)',
  'event Transfer(address indexed from,address indexed to,uint256 value)',
]);

async function usdcActivity(
  network: keyof typeof canonicalUsdc,
  signal: AbortSignal,
): Promise<Observation> {
  const { client, block, explorer } = await finalized(network, signal);
  const address = canonicalUsdc[network];
  const fromBlock = block.number > 99n ? block.number - 99n : 0n;
  const [decimals, logs] = await Promise.all([
    client.readContract({ address, abi: usdcAbi, functionName: 'decimals', blockNumber: block.number }),
    client.getLogs({ address, event: usdcAbi[1], fromBlock, toBlock: block.number, strict: true }),
  ]);
  if (decimals !== 6) throw new Error('Unexpected test USDC precision.');
  const transfers = logs.filter(
    ({ args }) => args.from !== ZERO && args.to !== ZERO && args.from !== args.to,
  );
  const amount = transfers.reduce((sum, log) => sum + log.args.value, 0n);
  return {
    value: formatUnits(amount, decimals) + ' test USDC',
    detail: `${transfers.length} ${transfers.length === 1 ? 'transfer' : 'transfers'} between distinct accounts · blocks ${fromBlock}–${block.number} · excludes mint and burn`,
    url: explorer + '/address/' + address,
  };
}

async function launches(signal: AbortSignal): Promise<Observation> {
  const { client, block, explorer } = await finalized('base', signal);
  const fromBlock = block.number > 99n ? block.number - 99n : 0n;
  if (!(await client.getCode({ address: FLAUNCH, blockNumber: block.number })))
    throw new Error('Flaunch contract unavailable.');
  const mints = await client.getLogs({
    address: FLAUNCH,
    event: transferAbi[0],
    args: { from: ZERO },
    fromBlock,
    toBlock: block.number,
    strict: true,
  });
  return {
    value: String(mints.length),
    detail: `Launch NFT mints · blocks ${fromBlock}–${block.number}`,
    url: explorer + '/address/' + FLAUNCH,
  };
}

async function providerJSON(url: string, signal: AbortSignal): Promise<unknown> {
  const response = await fetch(url, { signal, credentials: 'omit' });
  if (!response.ok) throw new Error('Provider returned HTTP ' + response.status);
  return response.json();
}

export function standardFee(data: unknown): number {
  if (!Array.isArray(data)) throw new Error('Invalid Circle fee response.');
  const fees = data.filter((row) => row?.finalityThreshold === 2000);
  const fee = fees[0]?.minimumFee;
  if (fees.length !== 1 || typeof fee !== 'number' || !Number.isFinite(fee) || fee < 0 || fee > 10000)
    throw new Error('Standard transfer fee unavailable.');
  return fee;
}

async function circle(signal: AbortSignal): Promise<Observation> {
  const url = 'https://iris-api-sandbox.circle.com/v2/burn/USDC/fees/10/3';
  return {
    value: standardFee(await providerJSON(url, signal)) + ' bps',
    detail: 'Unichain → Arbitrum · standard USDC transfer minimum',
    url,
  };
}

async function circleTreasuryFee(signal: AbortSignal): Promise<Observation> {
  const url = 'https://iris-api-sandbox.circle.com/v2/burn/USDC/fees/6/3';
  return {
    value: standardFee(await providerJSON(url, signal)) + ' bps',
    detail: 'Base → Arbitrum · standard transfer minimum for the treasury pair',
    url,
  };
}

export function routeCount(data: unknown): number {
  if (!Array.isArray(data)) throw new Error('Across route list unavailable.');
  const pairs = new Set<string>();
  for (const route of data) {
    if (
      route?.originChainId !== 84532 ||
      route.destinationChainId !== 421614 ||
      typeof route.originToken !== 'string' ||
      typeof route.destinationToken !== 'string' ||
      !isAddress(route.originToken) ||
      !isAddress(route.destinationToken)
    )
      throw new Error('Unexpected Across route identity.');
    pairs.add(route.originToken.toLowerCase() + '/' + route.destinationToken.toLowerCase());
  }
  return pairs.size;
}

async function across(signal: AbortSignal): Promise<Observation> {
  const url =
    'https://testnet.across.to/api/available-routes?originChainId=84532&destinationChainId=421614';
  return {
    value: routeCount(await providerJSON(url, signal)) + ' pairs',
    detail: 'Base → Arbitrum · listed token pairs',
    url,
  };
}

export const RESEARCH_READS = [
  { name: 'Ink Sepolia', title: 'Finalized head', run: (s: AbortSignal) => chainHead('ink', s) },
  {
    name: 'Arbitrum Sepolia',
    title: 'Finalized head',
    run: (s: AbortSignal) => chainHead('arbitrum', s),
  },
  {
    name: 'Ink USDC',
    title: 'Gross transferred',
    run: (signal: AbortSignal) => usdcActivity('ink', signal),
  },
  {
    name: 'Arbitrum USDC',
    title: 'Gross transferred',
    run: (signal: AbortSignal) => usdcActivity('arbitrum', signal),
  },
  { name: 'Chainlink', title: 'Sepolia reference mark', run: mark },
  { name: 'Chainlink', title: 'Archived epoch reference mark', run: archivedMark },
  { name: 'Circle CCTP', title: 'USDC fee schedule', run: circle },
  { name: 'Circle CCTP', title: 'Treasury pair fee', run: circleTreasuryFee },
  { name: 'Across', title: 'Testnet routes', run: across },
  { name: 'Flaunch', title: 'Base Sepolia launches', run: launches },
];

interface PublishedContract {
  name:
    | 'BrevisEpochReceipt'
    | 'EpochReplayBallot'
    | 'ConfidentialForecast'
    | 'TestnetTreasury'
    | 'ResearchRevenue';
  chainId: number;
  address: Address;
  runtimeHash: Hex;
  txHash: Hex;
  binding: Hex;
}

const registered = import.meta.glob<PublishedContract>('../data/research-contracts/*.json', {
  eager: true,
  import: 'default',
});
const getters = parseAbi([
  'function provenResult() view returns (bytes32)',
  'function agreedResult() view returns (bytes32)',
  'function submissions() view returns (uint8)',
  'function spent() view returns (uint256)',
  'function nativeForwarded() view returns (uint256)',
]);
const resultFields = {
  BrevisEpochReceipt: 'provenResult',
  EpochReplayBallot: 'agreedResult',
  ConfidentialForecast: 'submissions',
  TestnetTreasury: 'spent',
  ResearchRevenue: 'nativeForwarded',
} as const;
const resultNames = {
  BrevisEpochReceipt: 'Brevis proof result',
  EpochReplayBallot: 'EigenLayer quorum digest',
  ConfidentialForecast: 'Fhenix submissions',
  TestnetTreasury: 'Canary USDC dispatched',
  ResearchRevenue: 'Research ETH forwarded',
};

const deploymentNames: Record<PublishedContract['name'], string> = {
  BrevisEpochReceipt: 'Brevis epoch receipt',
  EpochReplayBallot: 'EigenLayer replay ballot',
  ConfidentialForecast: 'Fhenix confidential cohort',
  TestnetTreasury: 'Circle and Across treasury',
  ResearchRevenue: 'Flaunch revenue receiver',
};

export const UNREGISTERED_EXPERIMENTS = Object.entries(deploymentNames)
  .filter(([key]) => !Object.values(registered).some((record) => record.name === key))
  .map(([, label]) => label);

export const CONTRACT_READS = Object.values(registered).map((record) => ({
  name: resultNames[record.name],
  title: record.address + ' · ' + record.chainId,
  run: async (signal: AbortSignal): Promise<Observation> => {
    const network = (Object.keys(chains) as Array<keyof typeof chains>).find(
      (key) => chains[key][0].id === record.chainId,
    );
    if (!network) throw new Error('Unsupported contract chain.');
    const { client, block, explorer } = await finalized(network, signal);
    const code = await client.getCode({ address: record.address, blockNumber: block.number });
    if (!code || keccak256(code) !== record.runtimeHash)
      throw new Error('Registered deployment code mismatch.');
    const value = await client.readContract({
      abi: getters,
      address: record.address,
      functionName: resultFields[record.name],
      blockNumber: block.number,
    });
    const display =
      typeof value === 'bigint'
        ? formatUnits(value, record.name === 'ResearchRevenue' ? 18 : 6)
        : typeof value === 'number'
          ? String(value)
          : BigInt(value) === 0n
            ? 'Pending'
            : value;
    return {
      value: display,
      detail: 'Finalized block ' + block.number,
      url: explorer + '/address/' + record.address,
    };
  },
}));
