import { useEffect, useState } from 'react';
import { ForecastProfile } from './ForecastProfile';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { formatEther, formatUnits, type Hex, type PublicClient } from 'viem';
import { useAccount, useBalance, useConnect, useDisconnect, usePublicClient, useSwitchChain } from 'wagmi';
import { useConfig } from 'wagmi';
import { mockErc20Abi } from '../../abis/generated';
import { formatUnixUtc } from '../../lib/format';
import { CopyButton, ExplorerLink, ExternalLink } from '../ui/primitives';
import { href } from '../router';
import {
  BASE_PUBLIC_ROUTER_CANDIDATE,
  OPEN_LANES,
  V1_FINALIZED_HOOKS,
  isFinalizedV1Hook,
  openHookAbi,
  openLaneByChain,
  openLaneBySlug,
  publicRouterAbi,
  routerWasPublished,
  type LiveChainId,
  type OpenLane,
} from '../../live/addresses';
import { buildApprove, buildCommit, buildNoArg, buildReveal, buildSwap, type BuiltCall } from '../../live/calls';
import { decodeFeed, getLogsChunked } from '../../live/events';
import { fetchOpenEpoch, type OpenEpoch } from '../../live/epoch';
import { explainError } from '../../live/errors';
import { BIN_LABELS, CENTRE_BINS, EVEN_BINS, balanceBin, binShare, parseBins } from '../../live/forecastForm';
import { keeperAddresses, judgeKeeperForChain, keeperSummary, v1ProofForHook, v1ProofSummary } from '../../live/keepers';
import { LIVE_LANES } from '../../live/lanes';
import { primaryAction, type PrimaryAction } from '../../live/primaryAction';
import { forecastCommitment, wadToDecimal, type PhaseName } from '../../live/protocol';
import { randomSalt, readStoredReveal, revealStorageKey, saltFromHex, writeStoredReveal, type StoredReveal } from '../../live/salt';
import { pendingAccrual, swapAvailability, type LaneSnapshot } from '../../live/snapshot';
import { sendAndConfirm } from '../../live/tx';
import { activeWindow, chainNow, epochWindows, formatDuration, remainingSeconds, windowProgress, PHASE_DETAIL, PHASE_LABEL } from '../../live/windows';

const BIN_COLOURS = ['var(--alice)', 'var(--bob)', 'var(--signal)', 'var(--bob)', 'var(--alice)'];
const PLACEHOLDER_WINDOWS = [
  { key: 'commit' as const, label: 'Commit', start: 0, end: 0 },
  { key: 'reveal' as const, label: 'Reveal', start: 0, end: 0 },
  { key: 'observe' as const, label: 'Observe', start: 0, end: 0 },
  { key: 'close' as const, label: 'Close', start: 0, end: 0 },
];

function Blockie({ address }: { address: string }) {
  const nibbles = address.toLowerCase().replace(/^0x/, '');
  const cells: Array<{ x: number; y: number; fill: string }> = [];
  for (let y = 0; y < 5; y += 1) {
    for (let x = 0; x < 3; x += 1) {
      const nibble = Number.parseInt(nibbles[y * 3 + x] ?? '0', 16);
      if (nibble < 8) continue;
      const fill = `#${nibbles.slice((x + y) % 8, ((x + y) % 8) + 6).padEnd(6, 'a')}`;
      cells.push({ x, y, fill }, { x: 4 - x, y, fill });
    }
  }
  return <svg className="blockie" viewBox="0 0 5 5" aria-hidden="true">{cells.map((cell) => <rect key={`${cell.x}-${cell.y}`} x={cell.x} y={cell.y} width="1" height="1" fill={cell.fill} />)}</svg>;
}

export function AddressChip({ address, explorer, label }: { address: string; explorer?: string | undefined; label: string }) {
  return <span className="address-chip">
    <Blockie address={address} />
    {explorer ? <ExplorerLink explorer={explorer} kind="address" value={address} label={label} /> : <code className="mono-value" title={address}>{address.slice(0, 8)}…{address.slice(-4)}</code>}
    <CopyButton value={address} label={label} />
  </span>;
}

function TestnetAmount({ amount, symbol }: { amount: string; symbol: string }) {
  return <span>{amount} {symbol} <span className="fine">testnet · no market price</span></span>;
}

export function HeaderWallet() {
  const { address, isConnected, chain } = useAccount();
  const { connect, connectors, isPending, error } = useConnect();
  const { disconnect } = useDisconnect();
  const injected = connectors.find((connector) => connector.type === 'injected') ?? connectors[0];
  const lane = openLaneByChain(chain?.id);
  if (!isConnected || !address) {
    return <div className="header-wallet">
      <button type="button" className="button-link" disabled={isPending || !injected} onClick={() => { if (injected) connect({ connector: injected }); }}>{isPending ? 'Connecting…' : 'Connect wallet'}</button>
      {error ? <span className="sr-only">{explainError(error)}</span> : null}
    </div>;
  }
  return <div className="header-wallet">
    <AddressChip address={address} explorer={lane?.explorer} label="Connected wallet" />
    <button type="button" className="button-link quiet" onClick={() => disconnect()}>Disconnect</button>
  </div>;
}

function actionContext(lane: OpenLane, connected: boolean, walletChainId: number | null, epoch: OpenEpoch | undefined, now: number, binsValid: boolean, canBind: boolean, stored: StoredReveal | null): Parameters<typeof primaryAction>[0] {
  return {
    connected,
    walletChainId,
    laneChainId: lane.chainId,
    laneName: lane.name,
    hook: lane.hook,
    phase: epoch?.phase ?? null,
    loaded: Boolean(epoch),
    now,
    commitDeadline: epoch?.commitDeadline ?? 0,
    revealDeadline: epoch?.revealDeadline ?? 0,
    observationEndsAt: epoch?.observationEndsAt ?? 0,
    hasBeginReveal: epoch?.hasBeginReveal ?? false,
    hasLockCohort: epoch?.hasLockCohort ?? false,
    hasRequestClose: epoch?.hasRequestClose ?? false,
    accountCommitted: epoch?.self?.committed ?? false,
    accountRevealed: epoch?.self?.revealed ?? false,
    binsValid,
    canBindCommitment: canBind,
    hasStoredReveal: Boolean(stored),
  };
}

export function LiveView({ initialSlug }: { initialSlug?: string | null }) {
  const initial = openLaneBySlug(initialSlug)?.chainId ?? 84532;
  const [picked, setPicked] = useState<LiveChainId>(initial);
  useEffect(() => setPicked(initial), [initial]);
  const { address, isConnected, chainId } = useAccount();
  const lane = openLaneByChain(isLivePick(picked) ? picked : 84532) ?? OPEN_LANES[1] ?? OPEN_LANES[0]!;
  const client = usePublicClient({ chainId: lane.chainId });
  const config = useConfig();
  const queryClient = useQueryClient();
  const { connectAsync, connectors, isPending: connecting, error: connectError } = useConnect();
  const { switchChainAsync, isPending: switching, error: switchError } = useSwitchChain();
  const injected = connectors.find((connector) => connector.type === 'injected') ?? connectors[0];
  const epochQuery = useQuery({
    queryKey: ['open-epoch', lane.chainId, lane.hook, address ?? 'anon'],
    enabled: Boolean(client && lane.hook),
    refetchInterval: 4_000,
    queryFn: () => fetchOpenEpoch(client as unknown as PublicClient, lane, address),
  });
  const epoch = epochQuery.data;
  const [nowMs, setNowMs] = useState(() => Date.now());
  useEffect(() => {
    const timer = window.setInterval(() => setNowMs(Date.now()), 1000);
    return () => window.clearInterval(timer);
  }, []);
  const now = epoch ? chainNow(epoch.block.timestamp, epoch.fetchedAtMs, nowMs) : nowMs / 1000;
  const [bins, setBins] = useState<string[]>([...EVEN_BINS]);
  const [saltDraft, setSaltDraft] = useState('');
  const [pending, setPending] = useState<string | null>(null);
  const [txError, setTxError] = useState<string | null>(null);
  const [confirmation, setConfirmation] = useState<{ chainId: number; hash: Hex } | null>(null);
  const txHash = confirmation?.chainId === lane.chainId ? confirmation.hash : null;
  const [direction, setDirection] = useState(true);
  const [swapAmount, setSwapAmount] = useState('0.01');
  const storageKey = address && lane.hook && epoch ? revealStorageKey(lane.chainId, lane.hook, epoch.epoch, address) : null;
  const [saved, setSaved] = useState<{ key: string; reveal: StoredReveal } | null>(null);
  const stored = saved?.key === storageKey ? saved.reveal : null;
  useEffect(() => {
    setSaltDraft('');
    setTxError(null);
    try {
      const reveal = storageKey ? readStoredReveal(window.localStorage, storageKey) : null;
      setSaved(storageKey && reveal ? { key: storageKey, reveal } : null);
    } catch {
      setSaved(null);
      setTxError('Browser storage is unavailable. Allow local storage to save a commitment.');
    }
  }, [storageKey]);
  const parsed = parseBins(bins);
  const boundPool = epoch?.poolId && BigInt(epoch.gridHash) !== 0n && BigInt(epoch.rosterHash) !== 0n ? epoch.poolId : null;
  const canBind = Boolean(address && lane.hook && epoch && boundPool && BigInt(epoch.gridHash) !== 0n && BigInt(epoch.rosterHash) !== 0n && parsed.qWad);
  const revealReady = stored ?? saltRecord(saltDraft, bins);
  const revealBins = stored ? parseBins(stored.bins) : parsed;
  const action: PrimaryAction = epochQuery.isError
    ? { id: 'commit', label: 'Commit forecast', pendingLabel: 'Committing…', enabled: false, reason: explainError(epochQuery.error) }
    : primaryAction(actionContext(lane, Boolean(isConnected && address), chainId ?? null, epoch, now, (epoch?.phase === 'REVEAL' ? revealBins : parsed).error === null, canBind, revealReady));
  const native = useBalance({ address, chainId: lane.chainId, query: { enabled: Boolean(address) } });
  const feed = useQuery({
    queryKey: ['open-feed', lane.chainId, lane.hook],
    enabled: Boolean(client && lane.hook && epochQuery.data?.poolId),
    refetchInterval: 20_000,
    queryFn: async () => {
      const head = await (client as unknown as PublicClient).getBlockNumber();
      const from = head > 800n ? head - 800n : 0n;
      const pool = epochQuery.data?.poolId;
      if (!pool || !lane.hook) return [];
      const logs = await getLogsChunked(client as unknown as PublicClient, [lane.hook, lane.publicRouter ?? lane.hook], from, head, 800n);
      return decodeFeed(logs, { hook: lane.hook, router: lane.publicRouter ?? lane.hook, poolId: pool }).slice(-6);
    },
  });
  const windows = epoch ? epochWindows(epoch) : [];
  const currentWindow = epoch ? activeWindow(epoch.phase) : null;
  const accrual = epoch ? pendingAccrual(epoch as unknown as LaneSnapshot, now) : null;
  const swapState = epoch ? swapAvailability({ phase: epoch.phase, observationEndsAt: epoch.observationEndsAt, pool: { liquidity: epoch.pool?.liquidity ?? 0n } } as LaneSnapshot, now) : { ok: false as const, reason: lane.hook ? 'Reading the pool.' : 'Not deployed yet.' };
  const keeper = judgeKeeperForChain(lane.chainId);
  const keeperAddrs = keeperAddresses(keeper);
  const v1 = V1_FINALIZED_HOOKS.find((item) => item.chainId === lane.chainId);

  const run = async (id: string, call: BuiltCall | { error: string }) => {
    if ('error' in call) { setTxError(call.error); return; }
    setPending(id); setTxError(null); setConfirmation(null);
    try {
      const hash = await sendAndConfirm(config, lane.chainId, call);
      setConfirmation({ chainId: lane.chainId, hash });
      await queryClient.invalidateQueries({ queryKey: ['open-epoch', lane.chainId] });
    } catch (error) {
      setTxError(explainError(error));
    } finally {
      setPending(null);
    }
  };

  const onPrimary = () => {
    if (action.id === 'connect') {
      if (!injected) { setTxError('No injected wallet was found. Install MetaMask, Rabby, or Brave Wallet, then reload.'); return; }
      setPending('connect');
      void connectAsync({ connector: injected }).catch(error => setTxError(explainError(error))).finally(() => setPending(null));
      return;
    }
    if (action.id === 'switch') {
      setPending('switch');
      void switchChainAsync({ chainId: lane.chainId }).catch(error => setTxError(explainError(error))).finally(() => setPending(null));
      return;
    }
    if (!lane.hook || !epoch) return;
    if (action.id === 'beginReveal' || action.id === 'lockCohort' || action.id === 'close') {
      const name = action.id === 'beginReveal' ? 'beginReveal' : action.id === 'lockCohort' ? 'lockCohort' : 'requestClose';
      void run(action.id, buildNoArg(openHookAbi as never, lane.hook, name));
      return;
    }
    if (!address || !boundPool) return;
    if (action.id === 'commit' && parsed.qWad && !parsed.error) {
      const salt = stored && stored.bins.join('|') === bins.join('|') ? stored.salt : randomSalt();
      const commitment = forecastCommitment({ chainId: lane.chainId, hook: lane.hook, poolId: boundPool, epoch: epoch.epoch, openingReferenceTick: epoch.openingReferenceTick, gridHash: epoch.gridHash, rosterHash: epoch.rosterHash, curator: address, qWad: parsed.qWad as unknown as readonly [bigint, bigint, bigint, bigint, bigint], salt });
      const record = { salt, bins: [...bins], commitment };
      if (!storageKey) return;
      try {
        writeStoredReveal(window.localStorage, storageKey, record);
      } catch {
        setTxError('Could not save the reveal in this browser. No commitment was submitted.');
        return;
      }
      setSaved({ key: storageKey, reveal: record });
      void run('commit', buildCommit(openHookAbi as never, lane.hook, commitment));
      return;
    }
    if (action.id === 'reveal' && revealReady && revealBins.qWad && !revealBins.error) {
      void run('reveal', buildReveal(openHookAbi as never, lane.hook, revealBins.qWad, revealReady.salt));
    }
  };

  const swapParsed = parseSwapAmount(swapAmount);
  const selling = direction ? epoch?.token0 : epoch?.token1;
  const allowance = direction ? epoch?.balances?.allowance0 : epoch?.balances?.allowance1;
  const needsApproval = Boolean(swapParsed && allowance !== undefined && allowance < swapParsed);
  const routerForbidden = lane.publicRouter?.toLowerCase() === BASE_PUBLIC_ROUTER_CANDIDATE.toLowerCase() && !routerWasPublished(lane);

  return <div className="view view-live">
    <div className="live-wrap">
      <header className="studio-mast">
        <div>
          <p className="eyebrow">Uniswap v4 / Forecast studio</p>
          <h1 tabIndex={-1} data-route-heading>Commit the <em>five bins.</em></h1>
          <p className="lead">Where will the pool spend its time? Set your probabilities, seal the forecast and compare it with the observed tick time.</p>
          <p className="live-limits">Public testnet · Open roster · 32 curator limit</p>
        </div>
        <ForecastProfile bins={bins} valid={parsed.error === null} />
      </header>
      <div className="chain-switch" role="group" aria-label="Live chain">
        {OPEN_LANES.map((item) => <button key={item.slug} type="button" aria-pressed={item.chainId === lane.chainId} onClick={() => {
          setPicked(item.chainId);
          window.location.hash = href.live(item.slug);
        }}>{item.name}{item.hook ? '' : ' · not deployed yet'}</button>)}
      </div>
      <details className="epoch-guide"><summary>How to participate</summary><ol className="live-steps">
        <li><span>1 · Connect</span>Use the injected wallet on this chain.</li>
        <li><span>2 · Fund</span>{lane.faucets[0] ? <ExternalLink href={lane.faucets[0].href}>{lane.faucets[0].label}</ExternalLink> : 'Use a public faucet for this chain.'}</li>
        <li><span>3 · Forecast</span>Commit five bins, then reveal the same bins and salt.</li>
        <li><span>4 · Swap</span>Move the pool while the hook meters tick time.</li>
      </ol></details>
      {!lane.hook ? <p className="not-deployed" role="status">Not deployed yet. {lane.name} has no open-roster deployment json in this build. Commit, reveal, and swap stay off until that file names a hook.</p> : null}
      {lane.hook && isFinalizedV1Hook(lane.hook) ? <p className="not-deployed" role="alert">This configured hook is a finalized v1 deployment. The page will not send commit or reveal to it.</p> : null}
      <section className="telescope" aria-label="Epoch windows">
        {(windows.length ? windows : PLACEHOLDER_WINDOWS).map((span) => {
          const active = span.key === currentWindow;
          const left = epoch ? remainingSeconds(span.end, now) : 0;
          return <div key={span.key} className={active ? 'telescope-cell is-now' : 'telescope-cell'}>
            <span className="eyebrow">{span.label}{active && epoch ? ` · ${PHASE_LABEL[epoch.phase]}` : ''}</span>
            <strong>{epoch ? (active ? formatDuration(left) : formatUnixUtc(span.end).slice(5, 16)) : '—'}</strong>
            <span className="fine">{epoch ? (active ? 'remaining on the chain clock' : formatUnixUtc(span.start)) : (epochQuery.isError ? 'RPC unavailable.' : lane.hook ? 'Reading the epoch.' : 'Not deployed yet.')}</span>
            <span className="telescope-fill" aria-hidden="true"><i style={{ width: `${epoch ? windowProgress(span, now) * 100 : 0}%` }} /></span>
          </div>;
        })}
      </section>
      <div className="live-stage">
        <div>
          <section className="desk" aria-labelledby="forecast-desk">
            <h2 id="forecast-desk">Five-bin forecast</h2>
            <p className="fine">{epoch ? PHASE_DETAIL[epoch.phase] : (lane.hook ? 'Reading the epoch on this chain.' : 'The bins stay in this browser until a hook is configured.')} Each bin is at least 0.000001 and the five sum to 1.</p>
            <div className="bin-row">
              {BIN_LABELS.map((label, index) => <div className="bin" key={label}>
                <div className="bin-track" aria-hidden="true"><span className="bin-fill" style={{ height: `${Math.min(100, Math.max(0, binShare(bins[index] ?? '0') * 100))}%`, background: BIN_COLOURS[index] }} /></div>
                <label htmlFor={`bin-${index}`}>{label}</label>
                <input id={`bin-${index}`} aria-describedby="bin-sum" inputMode="decimal" value={bins[index] ?? ''} onChange={(event) => { const next = [...bins]; next[index] = event.target.value; setBins(next); setTxError(null); }} />
              </div>)}
            </div>
            <p className={parsed.error ? 'bin-sum is-bad' : 'bin-sum'} id="bin-sum">{parsed.error ?? 'The five bins sum to 1.'}</p>
            <div className="desk-actions">
              <button type="button" className="button-link" onClick={() => setBins([...EVEN_BINS])}>Even bins</button>
              <button type="button" className="button-link" onClick={() => setBins([...CENTRE_BINS])}>Centre-heavy</button>
              <button type="button" className="button-link" onClick={() => { const next = balanceBin(bins, 2); if (next) setBins(next); }}>Put the remainder in the centre</button>
            </div>
            {epoch?.phase === 'REVEAL' && !stored ? <label className="fine">Salt from the commit<input value={saltDraft} onChange={(event) => setSaltDraft(event.target.value)} spellCheck={false} /></label> : null}
            {stored ? <p className="fine">Saved reveal for this wallet and epoch: {stored.bins.join(' / ')}. <CopyButton value={stored.salt} label="reveal salt" /></p> : <p className="fine">The salt is created when you commit and kept in this browser. Another browser cannot reveal without it.</p>}
            <div className="desk-actions">
              <button type="button" className="button-link primary" disabled={!action.enabled || pending !== null || connecting || switching} onClick={onPrimary}>
                {pending === action.id || (action.id === 'connect' && connecting) || (action.id === 'switch' && switching) ? <><span className="live-spinner" aria-hidden="true" />{action.pendingLabel}</> : action.label}
              </button>
            </div>
            {action.reason ? <p className="fine" role="status">{action.reason}</p> : null}
            {txError || connectError || switchError ? <p className="tx-error" role="alert">{txError ?? explainError(connectError ?? switchError)}</p> : null}
            {txHash && lane.explorer ? <p className="fine">Confirmed. <ExplorerLink explorer={lane.explorer} kind="tx" value={txHash} label="Transaction" /></p> : null}
          </section>
          <section className="desk" aria-labelledby="swap-desk">
            <h2 id="swap-desk">Swap the pool</h2>
            <p className="fine">Swaps count only after activate moves the epoch to ACTIVE. {swapState.ok ? 'No minimum output is set. This is a testnet pool.' : swapState.reason} {accrual ? `About ${accrual.seconds}s of unflushed time sits in bin ${accrual.bin + 1}.` : ''}</p>
            <div className="swap-row">
              <button type="button" className="button-link" aria-pressed={direction} onClick={() => setDirection(true)}>{epoch?.symbols.token0 ?? 'token0'} to {epoch?.symbols.token1 ?? 'token1'}</button>
              <button type="button" className="button-link" aria-pressed={!direction} onClick={() => setDirection(false)}>{epoch?.symbols.token1 ?? 'token1'} to {epoch?.symbols.token0 ?? 'token0'}</button>
              <label className="sr-only" htmlFor="swap-amount">Amount in</label>
              <input id="swap-amount" inputMode="decimal" value={swapAmount} onChange={(event) => { setSwapAmount(event.target.value); setTxError(null); }} />
            </div>
            {epoch?.balances ? <p className="fine"><TestnetAmount amount={formatUnits(direction ? epoch.balances.wallet0 : epoch.balances.wallet1, 18)} symbol={direction ? epoch.symbols.token0 : epoch.symbols.token1} /></p> : null}
            <SwapButton
              enabled={Boolean(swapState.ok && lane.publicRouter && epoch?.poolKey && selling && swapParsed && address && isConnected && chainId === lane.chainId && !routerForbidden && pending === null)}
              pending={pending === 'approve' || pending === 'swap'}
              label={needsApproval ? `Approve ${direction ? epoch?.symbols.token0 : epoch?.symbols.token1}` : 'Swap'}
              pendingLabel={needsApproval ? 'Approving…' : 'Swapping…'}
              onClick={() => {
                if (!lane.publicRouter || !epoch?.poolKey || !selling || !swapParsed || !address) return;
                if (routerForbidden) { setTxError('That router address is not in an open-roster deployment summary.'); return; }
                if (needsApproval) void run('approve', buildApprove(selling, lane.publicRouter, swapParsed, mockErc20Abi as never));
                else void run('swap', buildSwap({ router: lane.publicRouter, abi: publicRouterAbi as never, poolKey: epoch.poolKey, zeroForOne: direction, amountIn: swapParsed, recipient: address }));
              }}
            />
            {!lane.publicRouter ? <p className="fine">Not deployed yet. No public router address is in this build.</p> : null}
          </section>
        </div>
        <aside>
          <section className="side-card" aria-labelledby="cohort-title">
            <h2 id="cohort-title">Cohort and scores</h2>
            {epoch ? <p className="fine">Epoch {epoch.epoch} · {PHASE_LABEL[epoch.phase]} · tick {epoch.pool?.tick ?? 'unread'} · {formatUnixUtc(Math.floor(now))}</p> : <p className="fine">{epochQuery.isError ? explainError(epochQuery.error) : lane.hook ? 'Reading the epoch.' : 'Not deployed yet.'}</p>}
            {native.data ? <p className="fine">Wallet <TestnetAmount amount={formatEther(native.data.value)} symbol={native.data.symbol} /></p> : null}
            <ul className="cohort-list">
              {(epoch?.cohort.length ? epoch.cohort : []).map((member) => <li key={member.address}>
                <AddressChip address={member.address} explorer={lane.explorer} label="Cohort wallet" />
                <span className="fine">{member.revealed ? 'Revealed' : member.committed ? 'Committed' : 'Joined'}{member.score !== null ? ` · score ${wadToDecimal(member.score)}` : ''}</span>
              </li>)}
            </ul>
            {epoch && epoch.cohort.length === 0 ? <p className="fine">No wallet has a forecast in the cohort read yet.</p> : null}
            {epoch?.cohortTruncated ? <p className="fine">The cohort is longer than 32. This page shows the first 32.</p> : null}
            {epoch?.epochScore ? <p className="fine">Measured occupancy, as shares of 1: {epoch.epochScore.map((value) => wadToDecimal(value)).join(', ')}. A score is not a return.</p> : null}
          </section>
          <section className="side-card" aria-labelledby="keeper-title">
            <h2 id="keeper-title">Keeper</h2>
            <p className="fine">{keeperSummary(keeper, lane)}</p>
            {keeper && keeperAddrs.adapter ? <p className="fine">Adapter <AddressChip address={keeperAddrs.adapter} explorer={lane.explorer} label="Keeper adapter" /></p> : null}
            {keeper && keeperAddrs.rc ? <p className="fine">Lasna reactive contract <AddressChip address={keeperAddrs.rc} label="Lasna reactive contract" /></p> : null}
            {keeper ? <p className="fine">Source {keeper.source}{keeper.epoch !== null ? ` · recorded epoch ${keeper.epoch}` : ''}.</p> : null}
          </section>
          <section className="side-card" aria-labelledby="contracts-title">
            <h2 id="contracts-title">Contracts on {lane.name}</h2>
            {lane.hook ? <p className="fine">Open-roster hook <AddressChip address={lane.hook} explorer={lane.explorer} label="Open-roster hook" /></p> : <p className="fine">Open-roster hook: not deployed yet.</p>}
            {lane.publicRouter ? <p className="fine">Public router <AddressChip address={lane.publicRouter} explorer={lane.explorer} label="Public router" /></p> : <p className="fine">Public router: not deployed yet.</p>}
            {v1 ? <p className="fine">Finalized v1 hook, not a commit target: <AddressChip address={v1.hook} explorer={lane.explorer} label="Finalized v1 hook" /></p> : null}
            <p className="fine"><a href={href.deployments(lane.slug)}>Finalized v1 evidence for {lane.name}</a></p>
            <ul className="fine">{lane.faucets.map((faucet) => <li key={faucet.href}><ExternalLink href={faucet.href}>{faucet.label}</ExternalLink></li>)}</ul>
          </section>
          <section className="side-card" aria-labelledby="feed-title">
            <h2 id="feed-title">Recent hook logs</h2>
            {feed.data && feed.data.length > 0 ? <ul className="cohort-list">{feed.data.map((event) => <li key={`${event.transactionHash}-${event.logIndex}`}><span>{event.kind}</span>{lane.explorer ? <ExplorerLink explorer={lane.explorer} kind="tx" value={event.transactionHash} label={event.kind} /> : null}</li>)}</ul> : <p className="fine">{lane.hook && epoch?.poolId ? (feed.isError ? 'Event read unavailable.' : feed.isPending ? 'Reading recent events…' : 'No decoded hook events in the last 800 blocks.') : lane.hook ? 'Reading the epoch.' : 'Not deployed yet, so there is no log range to read.'}</p>}
          </section>
        </aside>
      </div>
      <section className="side-card" aria-labelledby="v1-title">
        <h2 id="v1-title">Finalized v1 evidence</h2>
        <p className="fine">These hooks finished with a fixed two-curator roster. They are not the live epoch.</p>
        <ul className="cohort-list">{LIVE_LANES.map((item) => {
          const proof = v1ProofForHook(item.hook);
          return <li key={item.slug}><span>{item.name}</span><AddressChip address={item.hook} explorer={item.explorer} label={`${item.name} v1 hook`} /><a href={href.deployments(item.slug)}>Evidence</a>{proof ? <span className="fine">{v1ProofSummary(proof)} Close <ExplorerLink explorer={item.explorer} kind="tx" value={proof.closeTx} label="callback close" /> Finalize <ExplorerLink explorer={item.explorer} kind="tx" value={proof.finalizeTx} label="callback finalize" /></span> : null}</li>;
        })}</ul>
      </section>
      <a className="button-link" href={href.deployments()}>Open the testnet observatory ↗</a>
    </div>
  </div>;
}

function SwapButton({ enabled, pending, label, pendingLabel, onClick }: { enabled: boolean; pending: boolean; label: string; pendingLabel: string; onClick: () => void }) {
  return <button type="button" className="button-link primary" disabled={!enabled} onClick={onClick}>{pending ? <><span className="live-spinner" aria-hidden="true" />{pendingLabel}</> : label}</button>;
}

function isLivePick(chainId: number): chainId is LiveChainId {
  return OPEN_LANES.some((lane) => lane.chainId === chainId);
}

function parseSwapAmount(value: string): bigint | null {
  if (!/^(?:0|[1-9]\d*)(?:\.\d{1,18})?$/.test(value.trim()) || Number(value) === 0) return null;
  const [whole = '0', fraction = ''] = value.trim().split('.');
  return BigInt(whole) * 10n ** 18n + BigInt((fraction + '0'.repeat(18)).slice(0, 18));
}

function saltRecord(draft: string, bins: string[]): StoredReveal | null {
  try {
    return { salt: saltFromHex(draft), bins, commitment: `0x${'0'.repeat(64)}` };
  } catch {
    return null;
  }
}

export function phaseHeading(phase: PhaseName): string {
  return PHASE_LABEL[phase];
}
