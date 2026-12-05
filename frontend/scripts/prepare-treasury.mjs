// Translate an already obtained direct SpokePool quote into isolated treasury calldata.
// No wallet calls are performed. The operator must simulate and sign separately.
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { decodeFunctionData, encodeFunctionData, isAddress, isHash, padHex, parseAbi, zeroAddress } from 'viem';
import { providers } from './treasury-receipt.mjs';

const quoteAbi = parseAbi([
  'function deposit(bytes32 depositor,bytes32 recipient,bytes32 inputToken,bytes32 outputToken,uint256 inputAmount,uint256 outputAmount,uint256 destinationChainId,bytes32 exclusiveRelayer,uint32 quoteTime,uint32 fillDeadline,uint32 exclusivityDeadline,bytes message) payable',
]);
const treasuryAbi = parseAbi([
  'function depositQuoted(bytes32 operation,uint256 amount,uint256 output,uint32 quoteTime,uint32 deadline,address relayer,uint32 exclusivityDeadline)',
  'function burn(bytes32 operation,uint256 amount,uint256 maxFee)',
]);
const same = (a, b) => typeof a === 'string' && a.toLowerCase() === b.toLowerCase();
const word = (address) => padHex(address, { size: 32 }).toLowerCase();
const positiveUnits = (amount) => typeof amount === 'string' && /^[1-9]\d{0,6}$/.test(amount) && BigInt(amount) <= 1_000_000n;
const uint32 = (n) => Number.isSafeInteger(n) && n >= 0 && n <= 0xffff_ffff;

export function prepareTransfer({ rail, operation, amount, treasury, operator, receiver, chainTimestamp, quote, maxFee }) {
  if (![treasury, operator, receiver].every((address) => isAddress(address ?? '') && !same(address, zeroAddress)) ||
      !isHash(operation ?? '') || BigInt(operation) === 0n || !positiveUnits(amount) || !uint32(chainTimestamp)) {
    throw new Error('Missing or unsupported treasury intent.');
  }
  const units = BigInt(amount);
  if (rail === 'circle') {
    if (typeof maxFee !== 'string' || !/^\d{1,7}$/.test(maxFee) || BigInt(maxFee) >= units) {
      throw new Error('Circle fee bound must come from the exact Base-to-Arbitrum standard route.');
    }
    return {
      chainId: 84532, to: treasury, from: operator, operation, amount,
      minimumReceived: String(units - BigInt(maxFee)),
      data: encodeFunctionData({ abi: treasuryAbi, functionName: 'burn', args: [operation, units, BigInt(maxFee)] }),
    };
  }
  if (rail !== 'across' || quote?.chainId !== 84532 || !same(quote.to, providers.baseSpoke) ||
      !['0', '0x0'].includes(quote.value)) {
    throw new Error('Only a direct Base Sepolia SpokePool quote with zero native value is supported.');
  }
  const { functionName, args } = decodeFunctionData({ abi: quoteAbi, data: quote.data });
  const [depositor, recipient, inputToken, outputToken, input, output, destination, exclusiveRelayer,
    quoteTime, fillDeadline, exclusivityDeadline, message] = args;
  const relayer = `0x${exclusiveRelayer.slice(-40)}`;
  if (functionName !== 'deposit' || !same(depositor, word(operator)) || !same(recipient, word(receiver)) ||
      !same(inputToken, word(providers.baseUsdc)) || !same(outputToken, word(providers.arbUsdc)) ||
      input !== units || output <= 0n || destination !== 421614n || message !== '0x' ||
      !same(exclusiveRelayer, word(relayer)) || quoteTime > chainTimestamp || chainTimestamp - quoteTime > 300 ||
      fillDeadline <= chainTimestamp || fillDeadline > chainTimestamp + 21_600 ||
      (same(relayer, zeroAddress) ? exclusivityDeadline !== 0 :
        exclusivityDeadline <= chainTimestamp || exclusivityDeadline > fillDeadline)) {
    throw new Error('Quote terms do not match the canary intent or have expired.');
  }
  return {
    chainId: 84532, to: treasury, from: operator, operation, amount, minimumReceived: String(output),
    quoteTime, fillDeadline, exclusivityDeadline,
    data: encodeFunctionData({ abi: treasuryAbi, functionName: 'depositQuoted',
      args: [operation, units, output, quoteTime, fillDeadline, relayer, exclusivityDeadline] }),
  };
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  if (process.argv.length !== 3) throw new Error('Usage: node frontend/scripts/prepare-treasury.mjs INTENT.json');
  console.log(JSON.stringify(prepareTransfer(JSON.parse(readFileSync(process.argv[2], 'utf8'))), null, 2));
}
