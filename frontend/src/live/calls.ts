import type { Abi, AbiFunction, Address, Hex } from 'viem';
import { writesDisabledReason } from './addresses';

export interface BuiltCall {
  address: Address;
  abi: Abi;
  functionName: string;
  args: readonly unknown[];
}

export interface SwapRequest {
  router: Address;
  abi: Abi;
  poolKey: { currency0: Address; currency1: Address; fee: number; tickSpacing: number; hooks: Address };
  zeroForOne: boolean;
  amountIn: bigint;
  recipient: Address;
  /** Unix seconds. Used only when the published swap function has a deadline argument. */
  deadline?: bigint;
}

const MIN_SQRT_RATIO = 4295128739n;
const MAX_SQRT_RATIO = 1461446703485210103287273052203988822378723970342n;

export function findFunction(abi: Abi, name: string): AbiFunction | undefined {
  return abi.find((item): item is AbiFunction => item.type === 'function' && item.name === name);
}

export function functionMatches(abi: Abi, name: string, types: readonly string[]): boolean {
  const fn = findFunction(abi, name);
  if (!fn || fn.inputs.length !== types.length) return false;
  return fn.inputs.every((input, index) => input.type === types[index]);
}

function refuseHook(hook: Address): string | null {
  return writesDisabledReason(hook);
}

export function buildCommit(abi: Abi, hook: Address, commitment: Hex): BuiltCall | { error: string } {
  const refused = refuseHook(hook);
  if (refused) return { error: refused };
  if (!functionMatches(abi, 'commit', ['bytes32'])) return { error: 'The open-roster ABI has no commit(bytes32). No transaction was sent.' };
  return { address: hook, abi, functionName: 'commit', args: [commitment] };
}

export function buildReveal(abi: Abi, hook: Address, qWad: readonly bigint[], salt: Hex): BuiltCall | { error: string } {
  const refused = refuseHook(hook);
  if (refused) return { error: refused };
  if (qWad.length !== 5) return { error: 'Exactly five bins are required.' };
  if (functionMatches(abi, 'reveal', ['uint256[5]', 'bytes32'])) {
    return { address: hook, abi, functionName: 'reveal', args: [qWad, salt] };
  }
  if (functionMatches(abi, 'reveal', ['uint256[]', 'bytes32'])) {
    return { address: hook, abi, functionName: 'reveal', args: [qWad, salt] };
  }
  return { error: 'The open-roster ABI has no reveal(uint256[5], bytes32). No transaction was sent.' };
}

export function buildNoArg(abi: Abi, hook: Address, name: 'beginReveal' | 'lockCohort' | 'requestClose'): BuiltCall | { error: string } {
  const refused = refuseHook(hook);
  if (refused) return { error: refused };
  if (!functionMatches(abi, name, [])) return { error: `The open-roster ABI has no ${name}(). No transaction was sent.` };
  return { address: hook, abi, functionName: name, args: [] };
}

function namedSwap(fn: AbiFunction, request: SwapRequest): readonly unknown[] | null {
  const values: Record<string, unknown> = {
    key: request.poolKey,
    poolKey: request.poolKey,
    zeroForOne: request.zeroForOne,
    amountIn: request.amountIn,
    amount: request.amountIn,
    amountOutMinimum: 0n,
    amountOutMin: 0n,
    sqrtPriceLimitX96: request.zeroForOne ? MIN_SQRT_RATIO + 1n : MAX_SQRT_RATIO - 1n,
    recipient: request.recipient,
    to: request.recipient,
    deadline: request.deadline ?? (BigInt(Math.floor(Date.now() / 1000)) + 1200n),
  };
  if (!fn.inputs.some((input) => input.name === 'amountIn' || input.name === 'amount')) return null;
  if (fn.inputs.some((input) => input.name === 'amountSpecified')) return null;
  if (fn.inputs.some((input) => !input.name || !(input.name in values))) return null;
  return fn.inputs.map((input) => values[input.name ?? '']);
}

/** Binds a public-router swap only when every argument name is one this page can fill. */
export function buildSwap(request: SwapRequest): BuiltCall | { error: string } {
  const swaps = request.abi.filter((item): item is AbiFunction => item.type === 'function' && /swap/i.test(item.name) && item.stateMutability !== 'view' && item.stateMutability !== 'pure');
  for (const fn of swaps) {
    const args = namedSwap(fn, request);
    if (args) return { address: request.router, abi: request.abi, functionName: fn.name, args };
  }
  if (!swaps.length) return { error: 'The public router ABI has no swap function. No transaction was sent.' };
  return { error: 'The published swap function uses arguments this page does not fill. No transaction was sent.' };
}

export function buildApprove(token: Address, spender: Address, amount: bigint, abi: Abi): BuiltCall | { error: string } {
  if (writesDisabledReason(token)) return { error: 'Refusing to approve a finalized v1 hook.' };
  if (writesDisabledReason(spender)) return { error: 'Refusing to approve a finalized v1 hook as the spender.' };
  if (!functionMatches(abi, 'approve', ['address', 'uint256'])) return { error: 'The token ABI has no approve(address, uint256). No transaction was sent.' };
  return { address: token, abi, functionName: 'approve', args: [spender, amount] };
}
