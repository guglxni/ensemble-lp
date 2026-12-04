import { afterEach, describe, expect, it, vi } from 'vitest';
import { encodeAbiParameters, encodeEventTopics, parseAbi, toHex, zeroAddress } from 'viem';
import { RESEARCH_READS } from '../live/researchReads';

const hash = '0x' + '33'.repeat(32);
const alice = '0x1111111111111111111111111111111111111111';
const bob = '0x2222222222222222222222222222222222222222';
// Circle's published Ink testnet address.
const inkUsdc = '0xFabab97dCE620294D2B0b0e46C68964e326300Ac';
const transfer = parseAbi(['event Transfer(address indexed from,address indexed to,uint256 value)']);

function rpc(respond: (method: string, params: unknown[]) => unknown) {
  const stub = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const { id, method, params } = await new Request(input, init).json();
    return Response.json({ jsonrpc: '2.0', id, result: respond(method, params) });
  });
  vi.stubGlobal('fetch', stub);
  return stub;
}

function read(name: string) {
  return RESEARCH_READS.find((source) => source.name === name)!.run(new AbortController().signal);
}

afterEach(() => vi.unstubAllGlobals());

describe('research reads through the provider transport', () => {
  it('rejects an unexpected RPC chain before asking for block data', async () => {
    const calls = rpc(() => '0x1');
    await expect(read('Ink Sepolia')).rejects.toThrow(/chain ID mismatch/);
    expect(calls).toHaveBeenCalledTimes(1);
  });

  it('reads canonical test USDC at a finalized Ink height and excludes supply changes and self-transfers', async () => {
    const parties = [
      [zeroAddress, alice],
      [alice, bob],
      [alice, alice],
      [bob, zeroAddress],
    ] as const;
    rpc((method, params) => {
      if (method === 'eth_chainId') return toHex(763373);
      if (method === 'eth_getBlockByNumber') {
        expect(params[0]).toBe('finalized');
        return { number: '0x100', hash, timestamp: '0x1', transactions: [] };
      }
      if (method === 'eth_call') {
        expect(params[0]).toMatchObject({ to: inkUsdc });
        expect(params[1]).toBe('0x100');
        return encodeAbiParameters([{ type: 'uint8' }], [6]);
      }
      if (method === 'eth_getLogs') {
        expect(params[0]).toMatchObject({ address: inkUsdc, fromBlock: '0x9d', toBlock: '0x100' });
        return parties.map(([from, to], index) => ({
          address: inkUsdc,
          blockNumber: '0x100',
          blockHash: hash,
          transactionHash: hash,
          logIndex: toHex(index),
          transactionIndex: '0x0',
          removed: false,
          topics: encodeEventTopics({ abi: transfer, eventName: 'Transfer', args: { from, to } }),
          data: encodeAbiParameters([{ type: 'uint256' }], [2_500_000n]),
        }));
      }
      throw new Error('Unexpected method ' + method);
    });
    const observation = await read('Ink USDC');
    expect(observation.value).toBe('2.5 test USDC');
    expect(observation.detail).toContain('1 transfer between');
  });

  it('reports a successful empty Across catalogue as zero pairs', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: RequestInfo | URL) => {
        const url = new URL(String(input));
        expect(url.origin).toBe('https://testnet.across.to');
        expect(url.searchParams.get('destinationChainId')).toBe('421614');
        return Response.json([]);
      }),
    );
    expect((await read('Across')).value).toBe('0 pairs');
  });
});
