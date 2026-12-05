import { mkdtempSync, mkdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { afterEach, describe, expect, it } from 'vitest';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { cleanup, render, screen, within } from '@testing-library/react';
import { buildDeployments } from '../../scripts/sync-deployments.mjs';
import { DEPLOYMENTS } from '../data/deployments';
import type { DeploymentsData, ReactiveEvidence } from '../data/types';
import { DeploymentsView } from '../site/deployments/DeploymentsView';
import { reactiveVerdict, ReactivePanel, ReactiveSummaryCard } from '../site/deployments/ReactivePanel';
import pr8 from './fixtures/reactive-pr8.json';

afterEach(cleanup);

const PR8 = pr8 as unknown as ReactiveEvidence;

function data(reactive: DeploymentsData['reactive']): DeploymentsData {
  return { ...DEPLOYMENTS, reactive };
}

function proven(): ReactiveEvidence {
  const copy = structuredClone(PR8);
  copy.callbacks = {
    requested: 1,
    applied: 1,
    proven: true,
    destinationEvents: [{ event: 'EpochKeepApplied', kind: 'CLOSE', requestKey: '0x01', transaction: '0x02', block: 1, gasUsed: 1 }],
  };
  copy.manualFallback = [];
  copy.transactions = copy.transactions.filter((tx) => !tx.manualFallback);
  return copy;
}

describe('reactive panel', () => {
  it('claims nothing when no reactive evidence is bundled', () => {
    render(<ReactivePanel data={data(null)} />);
    expect(screen.getByText('Not in this build')).toBeInTheDocument();
    expect(screen.queryByText(/Callback proven/i)).not.toBeInTheDocument();
    expect(screen.getByRole('link', { name: /pull request #8/ })).toHaveAttribute('href', 'https://github.com/guglxni/ensemble-lp/pull/8');
  });

  it('labels the deployments tab as pending when evidence is absent', () => {
    render(<QueryClientProvider client={new QueryClient()}><DeploymentsView param={null} data={data(null)} /></QueryClientProvider>);
    expect(screen.getByRole('link', { name: 'Reactive Lasna (pending)' })).toHaveAttribute('href', '#/deployments/reactive');
  });

  it('renders PR #8 evidence as deployed and armed but with the callback NOT proven', () => {
    render(<ReactivePanel data={data(PR8)} />);
    expect(screen.getByText('Deployed')).toBeInTheDocument();
    expect(screen.getByText('Subscribed and cross-bound while armed')).toBeInTheDocument();
    expect(screen.getAllByText('Callback NOT proven').length).toBeGreaterThan(0);
    expect(screen.queryByText('Callback proven')).not.toBeInTheDocument();
    expect(screen.getByRole('note')).toHaveTextContent('The RC recorded 0 callback requests and the adapter recorded 0 destination events.');
    expect(screen.getByRole('note')).toHaveTextContent('labelled manual fallback (fallback-close, fallback-finalize), which is not Reactive evidence');
  });

  it('shows finalized epoch 5 evidence on the Ethereum callback proof card', () => {
    render(<DeploymentsView param="reactive" />);
    const proof = within(screen.getByRole('heading', { name: 'Ethereum Sepolia callback proof' }).closest('article')!);
    expect(proof.getByText(/closed and finalized v1 epoch 5/)).toBeInTheDocument();
    expect(proof.getByRole('link', { name: /Close receipt/ })).toHaveAttribute(
      'href', 'https://sepolia.etherscan.io/tx/0x0d8031bf8c9202af7969082011d0e38d2374dd441f885af741ed79f0a1bb5a5b');
    expect(proof.getByRole('link', { name: /Finalization receipt/ })).toHaveAttribute(
      'href', 'https://sepolia.etherscan.io/tx/0x0a4b7e6242afa5375113144f8814165de65da725000cfe2904a05fef8b221ab0');
    expect(proof.getByRole('link', { name: /Evidence record/ })).toHaveAttribute(
      'href', 'https://github.com/guglxni/ensemble-lp/blob/main/deployments/reactive/ethereum-callback-proof.json');
    expect(screen.getByRole('heading', { name: /Archived keeper trial/ })).toBeInTheDocument();
  });

  it('labels each manual fallback transaction and links Lasna rows to the Lasna explorer', () => {
    render(<ReactivePanel data={data(PR8)} />);
    const table = screen.getByRole('table', { name: /Keeper transactions/ });
    expect(within(table).getAllByText('Manual fallback')).toHaveLength(2);
    const rc = PR8.transactions.find((tx) => tx.stage === 'deploy-rc')!;
    expect(within(table).getByRole('link', { name: new RegExp(rc.hash) })).toHaveAttribute('href', `https://lasna.reactscan.net/tx/${rc.hash}`);
    expect(PR8.transactions).toHaveLength(21);
  });

  it('shows the retained Cron100 filter finding with decoded values', () => {
    render(<ReactivePanel data={data(PR8)} />);
    const finding = screen.getByRole('region', { name: /Finding: The frozen RC react\(\) filter/ });
    expect(finding).toHaveTextContent('opCode = 2');
    expect(finding).toHaveTextContent('opCode == 1');
    expect(finding).toHaveTextContent('dataLength = 0');
    expect(within(finding).getByRole('link', { name: /Read the retained finding/ })).toHaveAttribute('href', 'https://github.com/guglxni/ensemble-lp/blob/main/verification/HOOK-10-REACTIVE-TESTNET-FINDING-01.md');
  });

  it('only says "Callback proven" when requests and applied destination events both exist', () => {
    expect(reactiveVerdict(PR8).title).toBe('Callback NOT proven');
    expect(reactiveVerdict(proven()).title).toBe('Callback proven');
    const requestedOnly = structuredClone(PR8);
    requestedOnly.callbacks.requested = 3;
    expect(reactiveVerdict(requestedOnly).title).toBe('Callback NOT proven');
    render(<ReactiveSummaryCard data={data(proven())} />);
    expect(screen.getByText('Callback proven')).toBeInTheDocument();
  });

  it('refuses to interpret an unrecognised schema', () => {
    render(<ReactivePanel data={data({ recognised: false, schema: 'ensemblelp-reactive-keeper/v9', sources: [{ path: 'deployments/reactive/summary.json', sha256: 'a'.repeat(64) }] })} />);
    expect(screen.getByText('Unrecognised evidence')).toBeInTheDocument();
    expect(screen.getByText('ensemblelp-reactive-keeper/v9')).toBeInTheDocument();
  });
});

describe('reactive normalisation in the sync script', () => {
  function tree(summary: Record<string, unknown>) {
    const root = mkdtempSync(join(tmpdir(), 'ensemblelp-reactive-'));
    mkdirSync(join(root, 'reactive'), { recursive: true });
    writeFileSync(join(root, 'reactive', 'summary.json'), JSON.stringify(summary));
    return root;
  }

  it('returns no reactive evidence when deployments/reactive is absent', () => {
    expect(buildDeployments(mkdtempSync(join(tmpdir(), 'ensemblelp-empty-'))).reactive).toBeNull();
  });

  it('marks a summary with requests but no EpochKeepApplied event as not proven', () => {
    const root = tree({ schema: 'ensemblelp-reactive-keeper/v1', transactions: [], keeper: { rcRequests: [{}], destinationEvents: [{ event: 'EpochKeepIgnored' }] } });
    const reactive = buildDeployments(root).reactive as ReactiveEvidence;
    expect(reactive.callbacks).toMatchObject({ requested: 1, applied: 0, proven: false });
  });

  it('marks a summary with requests and an applied event as proven', () => {
    const root = tree({ schema: 'ensemblelp-reactive-keeper/v1', transactions: [], keeper: { rcRequests: [{}], destinationEvents: [{ event: 'EpochKeepApplied', transactionHash: '0xab' }] } });
    expect((buildDeployments(root).reactive as ReactiveEvidence).callbacks.proven).toBe(true);
  });

  it('flags an unknown schema instead of guessing', () => {
    expect(buildDeployments(tree({ schema: 'something-else/v1' })).reactive).toMatchObject({ recognised: false, schema: 'something-else/v1' });
  });
});
