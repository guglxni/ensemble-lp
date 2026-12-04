import { waitForTransactionReceipt, writeContract, simulateContract } from 'wagmi/actions';
import type { Config } from 'wagmi';
import type { Hex } from 'viem';
import type { BuiltCall } from './calls';

/** Simulate, submit, and wait until the transaction is in a block. The hash alone is not success. */
export async function sendAndConfirm(config: Config, chainId: number, call: BuiltCall): Promise<Hex> {
  const request = { address: call.address, abi: call.abi, functionName: call.functionName, args: call.args, chainId };
  await simulateContract(config, request as never);
  const hash = await writeContract(config, request as never);
  const receipt = await waitForTransactionReceipt(config, { hash, chainId, confirmations: 1 });
  if (receipt.status !== 'success') throw new Error('The transaction was mined and reverted.');
  return hash;
}
