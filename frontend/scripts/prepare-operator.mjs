// Produce an unsigned wallet request for a verified ballot or confidential cohort after a fresh simulation.
import networks from '../src/live/researchNetworks.json' with { type: 'json' };
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import {
  createPublicClient,
  encodeFunctionData,
  http,
  isAddress,
  isHash,
  isHex,
  keccak256,
  zeroHash,
} from 'viem';

const [chain, contract, account, operation, input, ...extra] = process.argv.slice(2);
const actions = {
  attest: ['EpochReplayBallot', 'EpochEvidence'],
  submit: ['ConfidentialForecast', 'ConfidentialForecast'],
  publish: ['ConfidentialForecast', 'ConfidentialForecast'],
};
if (
  !Object.hasOwn(networks, chain) ||
  !isAddress(contract ?? '') ||
  !isAddress(account ?? '') ||
  !Object.hasOwn(actions, operation) ||
  extra.length ||
  (operation === 'publish' ? input : !input)
) {
  throw new Error(
    'Expected testnet chain, registered contract address, wallet address and attest <lane> | submit <encrypted batch file> | publish.',
  );
}
const [name, artifactSource] = actions[operation];
const read = (path) => JSON.parse(readFileSync(path, 'utf8'));
const record = read(
  new URL(
    '../src/data/research-contracts/' + chain + '-' + contract.toLowerCase() + '.json',
    import.meta.url,
  ),
);
if (
  record.chainId !== Number(chain) ||
  record.name !== name ||
  record.address.toLowerCase() !== contract.toLowerCase()
) {
  throw new Error('Wrong registration for operation.');
}
const { abi } = read(
  new URL('../../protocol/out/' + artifactSource + '.sol/' + name + '.json', import.meta.url),
);
const client = createPublicClient({
  transport: http(networks[chain], { retryCount: 0, timeout: 10000 }),
});
const [chainId, block] = await Promise.all([
  client.getChainId(),
  client.getBlock({ blockTag: 'finalized' }),
]);
if (chainId !== record.chainId || block.number < BigInt(record.blockNumber))
  throw new Error('Wrong chain or unfinalized deployment.');
const code = await client.getCode({ address: contract, blockNumber: block.number });
if (!code || keccak256(code) !== record.runtimeHash)
  throw new Error('Contract runtime differs from registered deployment.');

let args = [];
if (operation === 'attest') {
  const script = fileURLToPath(new URL('./epoch-witness.mjs', import.meta.url));
  const witness = JSON.parse(
    execFileSync(process.execPath, [script, input, '--live'], { encoding: 'utf8', timeout: 30000 }),
  );
  if (
    witness.source !== 'finalized-rpc' ||
    witness.task !== record.binding ||
    !isHash(witness.result) ||
    witness.result === zeroHash
  ) {
    throw new Error('Replay witness differs from the registered epoch task.');
  }
  args = [witness.task, witness.result];
}
if (operation === 'submit') {
  const batch = read(input);
  if (
    batch.chainId !== chainId ||
    !isAddress(batch.sender ?? '') ||
    batch.sender.toLowerCase() !== account.toLowerCase() ||
    batch.epochIdentity !== record.binding ||
    !Array.isArray(batch.inputs) ||
    batch.inputs.length !== 5 ||
    !isHex(batch.proof) ||
    batch.proof.length < 4 ||
    batch.proof.length % 2 !== 0
  ) {
    throw new Error('Encrypted batch does not match wallet, network, cohort and proof encoding.');
  }
  const inputs = batch.inputs.map((item) => {
    if (
      item.securityZone !== 0 ||
      item.utype !== 2 ||
      typeof item.ctHash !== 'string' ||
      !/^(?:0x[0-9a-fA-F]{1,64}|[0-9]{1,78})$/.test(item.ctHash)
    )
      throw new Error('Expected a zone-zero encrypted uint8 handle.');
    const handle = BigInt(item.ctHash);
    if (handle <= 0n || handle >= 2n ** 256n) throw new Error('Invalid ciphertext handle.');
    return { ctHash: handle, securityZone: 0, utype: 2 };
  });
  args = [record.binding, inputs, batch.proof];
}
const request = { address: contract, abi, functionName: operation, account, args };
await client.simulateContract(request);
const gas = await client.estimateContractGas(request);
console.log(
  JSON.stringify(
    {
      chainId,
      from: account,
      to: contract,
      value: '0x0',
      data: encodeFunctionData(request),
      estimatedGas: gas.toString(),
      operation,
      binding: record.binding,
      checkedFinalizedBlock: block.number.toString(),
    },
    null,
    2,
  ),
);
