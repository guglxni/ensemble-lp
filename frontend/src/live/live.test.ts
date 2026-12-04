import type { Abi } from 'viem';
import { describe, expect, it } from 'vitest';
import {
  BASE_PUBLIC_ROUTER_CANDIDATE,
  OPEN_LANES,
  V1_FINALIZED_HOOKS,
  isFinalizedV1Hook,
  openLaneByChain,
  routerWasPublished,
  writesDisabledReason,
} from '../live/addresses';
import { buildCommit, buildReveal, buildSwap } from '../live/calls';
import { decodeFeed } from '../live/events';
import { normalizeRoster, phaseOf } from '../live/epochParse';
import { balanceBin, parseBins } from '../live/forecastForm';
import { judgeKeeperForChain, keeperSummary, v1ProofForHook, v1ProofSummary } from '../live/keepers';
import { primaryAction } from '../live/primaryAction';
import { FORECAST_DOMAIN, forecastCommitment } from '../live/protocol';
import { saltFromHex } from '../live/salt';
import { swapAvailability } from '../live/snapshot';
import { chainNow, epochWindows, formatDuration, remainingSeconds, windowProgress } from '../live/windows';
import { keccak256, toBytes, type Address, type Hex } from 'viem';

const ZERO = `0x${'0'.repeat(64)}` as Hex;
const HOOK = '0x0000000000000000000000000000000000000001' as Address;
const base = () => ({
  connected: true,
  walletChainId: 84532,
  laneChainId: 84532,
  laneName: 'Base Sepolia',
  hook: HOOK,
  phase: 'COMMIT' as const,
  loaded: true,
  now: 100,
  commitDeadline: 200,
  revealDeadline: 300,
  observationEndsAt: 400,
  hasBeginReveal: true,
  hasLockCohort: true,
  hasRequestClose: true,
  accountCommitted: false,
  accountRevealed: false,
  binsValid: true,
  canBindCommitment: true,
  hasStoredReveal: true,
});

describe('epoch windows', () => {
  const clock = { openedAt: 1_000, commitDeadline: 2_000, revealDeadline: 3_000, observationStartedAt: 3_100, observationEndsAt: 4_000, fixedCloseCap: 5_000 };

  it('names the four windows in order and measures the chain clock', () => {
    expect(epochWindows(clock).map((span) => span.key)).toEqual(['commit', 'reveal', 'observe', 'close']);
    expect(remainingSeconds(2_000, 1_500)).toBe(500);
    expect(remainingSeconds(2_000, 2_000)).toBe(0);
    expect(formatDuration(90)).toBe('1m 30s');
    expect(formatDuration(3_661)).toBe('1h 1m');
    expect(formatDuration(90_000)).toBe('1d 1h');
    expect(chainNow(1_000, 5_000, 8_000)).toBe(1_003);
    expect(chainNow(1_000, 8_000, 5_000)).toBe(1_000);
    const commit = epochWindows(clock)[0]!;
    expect(windowProgress(commit, 1_500)).toBeCloseTo(0.5);
  });
});

describe('forecast validation', () => {
  it('accepts five bins that sum to 1 and rejects a short bin', () => {
    expect(parseBins(['0.2', '0.2', '0.2', '0.2', '0.2']).error).toBeNull();
    expect(parseBins(['0.5', '0.5', '0', '0', '0']).error).toMatch(/0\.000001/);
    expect(balanceBin(['0.2', '0.2', '0', '0.2', '0.2'], 2)).toEqual(['0.2', '0.2', '0.2', '0.2', '0.2']);
  });

  it('binds the commitment to the chain, hook, and salt', () => {
    const shared = { chainId: 84532, hook: HOOK, poolId: ZERO, epoch: 1, openingReferenceTick: 0, gridHash: ZERO, rosterHash: ZERO, curator: HOOK, qWad: [200000000000000000n, 200000000000000000n, 200000000000000000n, 200000000000000000n, 200000000000000000n] as const };
    const salt = saltFromHex(`0x${'ab'.repeat(32)}`);
    expect(forecastCommitment({ ...shared, salt })).not.toBe(forecastCommitment({ ...shared, salt: saltFromHex(`0x${'cd'.repeat(32)}`) }));
    expect(FORECAST_DOMAIN).toBe(keccak256(toBytes('ENSEMBLELP_OCCUPANCY_V1')));
  });
});

describe('address config', () => {
  it('binds the judge-demo addresses and leaves a missing hook unlabeled as live', () => {
    expect(OPEN_LANES.map((lane) => lane.chainId)).toEqual([11155111, 84532, 1301]);
    const bySlug = Object.fromEntries(OPEN_LANES.map((lane) => [lane.slug, lane]));
    expect(bySlug['ethereum-sepolia']?.hook).toBe('0x4619f77908B6377a993F5E90B5dEf07F9Af48040');
    expect(bySlug['ethereum-sepolia']?.publicRouter).toBe('0x3b2AA16DB35cBC5F8168B4A00aEd0B65a9232233');
    expect(bySlug['ethereum-sepolia']?.poolId).toBe('0xd9316b3b7001261752f85765d8e26b57978b4fb475740cee0ad4e3437f5b0919');
    expect(bySlug['ethereum-sepolia']?.epoch).toBe(2);
    expect(bySlug['ethereum-sepolia']?.commitDeadline).toBe(1797004824);
    expect(bySlug['ethereum-sepolia']?.revealDeadline).toBe(1797019224);
    expect(bySlug['base-sepolia']?.hook).toBe('0xb4904CF42970487C3fD53f7faA7546E6f2ecc040');
    expect(bySlug['base-sepolia']?.publicRouter).toBe('0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7');
    expect(bySlug['base-sepolia']?.poolId).toBe('0x25bd53b5116d92124328908bf47c898c76aa9187581f2696faa1ef2821f40843');
    expect(bySlug['base-sepolia']?.commitDeadline).toBe(1797004814);
    expect(bySlug['unichain-sepolia']?.hook).toBe('0xb7EFb6462ac8B96b0d2673877B6542B25Cb9c040');
    expect(bySlug['unichain-sepolia']?.publicRouter).toBe('0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7');
    expect(bySlug['unichain-sepolia']?.poolId).toBe('0x1b0c71027e46625f012c9f8b75f3454728d6ce88cfacab64d034af225ad778fb');
    expect(bySlug['unichain-sepolia']?.revealDeadline).toBe(1797019217);
    for (const lane of OPEN_LANES) {
      expect(isFinalizedV1Hook(lane.hook)).toBe(false);
      expect(writesDisabledReason(lane.hook)).toBeNull();
      expect(routerWasPublished(lane)).toBe(true);
    }
    expect(writesDisabledReason(null)).toMatch(/Not deployed yet/);
    expect(openLaneByChain(11155111)?.name).toBe('Ethereum Sepolia');
  });

  it('refuses commit and reveal on every finalized v1 hook', () => {
    expect(V1_FINALIZED_HOOKS.map((lane) => lane.hook.toLowerCase())).toEqual([
      '0xd519e52279248fa5d1e64b9201535c295fbb8040',
      '0x26e1868d9a037c642dc85e9f96874bb9858d4040',
      '0xecac20969abf12542b1b5f28af4931f3be464040',
    ]);
    for (const lane of V1_FINALIZED_HOOKS) {
      expect(isFinalizedV1Hook(lane.hook)).toBe(true);
      expect(buildCommit([], lane.hook, ZERO)).toMatchObject({ error: expect.stringMatching(/finalized v1/) });
      expect(buildReveal([], lane.hook, [1n, 1n, 1n, 1n, 1n], ZERO)).toMatchObject({ error: expect.stringMatching(/finalized v1/) });
    }
    const publishedRouter = OPEN_LANES.filter((lane) => lane.publicRouter?.toLowerCase() === BASE_PUBLIC_ROUTER_CANDIDATE.toLowerCase());
    expect(publishedRouter.map((lane) => lane.slug).sort()).toEqual(['base-sepolia', 'unichain-sepolia']);
    expect(publishedRouter.every(routerWasPublished)).toBe(true);
  });

  it('binds the paused judge keeper and keeps the Unichain v1 proof unattested', () => {
    const ethereum = judgeKeeperForChain(11155111);
    const baseLane = judgeKeeperForChain(84532);
    const unichain = judgeKeeperForChain(1301);
    expect(ethereum).toMatchObject({ adapter: '0x64369E7C77C64Ab8B90999B5147c4E0e6b9dF80c', rc: '0x86B17Bf9eA1029dE5974f7e460dAcf5860100553', hook: '0x4619f77908B6377a993F5E90B5dEf07F9Af48040', paused: true, epoch: 2 });
    expect(baseLane).toMatchObject({ adapter: '0x94b45f08B554e6522b75F8B0388f312981FeD7E7', hook: '0xb4904CF42970487C3fD53f7faA7546E6f2ecc040', paused: true });
    expect(unichain).toMatchObject({ adapter: '0x94b45f08B554e6522b75F8B0388f312981FeD7E7', hook: '0xb7EFb6462ac8B96b0d2673877B6542B25Cb9c040', rc: ethereum?.rc, paused: true });
    expect(keeperSummary(ethereum, OPEN_LANES[0]!)).toMatch(/Paused/);
    expect(keeperSummary(ethereum, OPEN_LANES[0]!)).toMatch(/did not close or finalize/);
    expect(keeperSummary(undefined, OPEN_LANES[1]!)).toMatch(/No keeper record/);
    const proof = v1ProofForHook('0xecAC20969ABf12542B1B5F28aF4931f3bE464040');
    expect(proof).toMatchObject({
      attested: false,
      epoch: 2,
      closeTx: '0x1d3e33d948bff6242968d57b97a032cbc61d1cab575cfcbb56f7fec97d094c90',
      finalizeTx: '0x3af35d0739733388898d8de441988e4968c1d5385a072b1936734db27464f6e7',
    });
    expect(v1ProofSummary(proof!)).toMatch(/not fully attested/);
    expect(v1ProofForHook(OPEN_LANES[2]!.hook!)).toBeUndefined();
  });
});

describe('the next action', () => {
  it('walks connect, switch, commit, and the closed v1 case', () => {
    expect(primaryAction({ ...base(), connected: false }).label).toBe('Connect wallet');
    expect(primaryAction({ ...base(), walletChainId: 1 }).label).toBe('Switch to Base Sepolia');
    expect(primaryAction({ ...base(), walletChainId: 11155111, laneChainId: 11155111, laneName: 'Ethereum Sepolia' }).id).toBe('commit');
    expect(primaryAction(base()).id).toBe('commit');
    expect(primaryAction({ ...base(), hook: null }).reason).toMatch(/Not deployed yet/);
    expect(primaryAction({ ...base(), hook: V1_FINALIZED_HOOKS[1]!.hook }).reason).toMatch(/finalized v1/);
    expect(primaryAction({ ...base(), phase: 'REVEAL', accountCommitted: true, hasStoredReveal: false }).reason).toMatch(/salt/);
  });
});

describe('call binding', () => {
  it('swaps only when every argument name is one the page can fill', () => {
    const abi = [{
      type: 'function', name: 'swapExactInput', stateMutability: 'nonpayable', inputs: [
        { name: 'key', type: 'tuple', components: [] },
        { name: 'zeroForOne', type: 'bool' },
        { name: 'amountIn', type: 'uint256' },
        { name: 'amountOutMinimum', type: 'uint256' },
        { name: 'recipient', type: 'address' },
        { name: 'deadline', type: 'uint256' },
      ], outputs: [],
    }, {
      type: 'function', name: 'swap', stateMutability: 'nonpayable', inputs: [
        { name: 'key', type: 'tuple', components: [] },
        { name: 'zeroForOne', type: 'bool' },
        { name: 'amountSpecified', type: 'int256' },
      ], outputs: [],
    }] as const satisfies Abi;
    const call = buildSwap({
      router: HOOK, abi, zeroForOne: true, amountIn: 1n, recipient: HOOK,
      poolKey: { currency0: HOOK, currency1: HOOK, fee: 0, tickSpacing: 60, hooks: HOOK },
    });
    expect(call).toMatchObject({ functionName: 'swapExactInput' });
    expect(buildSwap({ router: HOOK, abi: [], zeroForOne: true, amountIn: 1n, recipient: HOOK, poolKey: { currency0: HOOK, currency1: HOOK, fee: 0, tickSpacing: 60, hooks: HOOK } })).toMatchObject({ error: expect.stringMatching(/no swap/) });
  });

  it('parses a roster tuple and an address list', () => {
    expect(phaseOf(1)).toBe('COMMIT');
    expect(phaseOf(9)).toBeNull();
    const alice = '0x0000000000000000000000000000000000000002';
    expect(normalizeRoster([alice, '0x0000000000000000000000000000000000000000']).addresses).toEqual([alice]);
    expect(decodeFeed([], { hook: HOOK, router: HOOK, poolId: ZERO })).toEqual([]);
    expect(swapAvailability(undefined, 0).ok).toBe(false);
  });
});
