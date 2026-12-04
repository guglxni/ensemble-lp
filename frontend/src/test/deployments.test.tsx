import { afterEach, describe, expect, it } from 'vitest';
import type { ReactElement } from 'react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { cleanup, fireEvent, render as renderView, screen, within } from '@testing-library/react';
import { DEPLOYMENTS, laneVerified, occupancy, testnetTotals } from '../data/deployments';
import type { DeploymentsData } from '../data/types';
import { DeploymentsView } from '../site/deployments/DeploymentsView';
import { decodeHookFlags, HOOK_FLAGS } from '../site/deployments/LaneDetail';

afterEach(cleanup);

function render(view: ReactElement) {
  return renderView(<QueryClientProvider client={new QueryClient()}>{view}</QueryClientProvider>);
}

function withLane(mutate: (data: DeploymentsData) => void): DeploymentsData {
  const copy = structuredClone(DEPLOYMENTS);
  mutate(copy);
  return copy;
}

describe('deployment evidence selectors', () => {
  it('counts three verified lanes and 90 finalized receipts from the bundle', () => {
    expect(testnetTotals()).toEqual({ lanes: 3, verifiedLanes: 3, transactions: 90, finalized: 90, swaps: 6 });
  });

  it('does not call a lane verified when one receipt is above the finalized head', () => {
    const data = withLane((copy) => { copy.lanes[0]!.verify.finalizedCount = 29; });
    expect(laneVerified(data.lanes[0]!)).toBe(false);
    expect(testnetTotals(data).verifiedLanes).toBe(2);
  });

  it('measures occupancy as elapsedSeconds over the observation window', () => {
    for (const lane of DEPLOYMENTS.lanes) {
      const shares = occupancy(lane);
      expect(shares.map((entry) => entry.seconds)).toEqual(lane.epoch.elapsedSeconds);
      expect(shares.reduce((sum, entry) => sum + entry.seconds, 0)).toBe(lane.epoch.observationSeconds);
    }
  });

  it('decodes the 14 v4 hook permission bits with only AFTER_SWAP set', () => {
    expect(HOOK_FLAGS).toHaveLength(14);
    for (const lane of DEPLOYMENTS.lanes) {
      const set = decodeHookFlags(lane.hook.address).filter((flag) => flag.set);
      expect(set).toEqual([{ name: 'AFTER_SWAP', bit: 6, set: true }]);
    }
    expect(decodeHookFlags('0x00000000000000000000000000000000000000c0').filter((flag) => flag.set).map((flag) => flag.name)).toEqual(['BEFORE_SWAP', 'AFTER_SWAP']);
  });
});

describe('deployments view', () => {
  it('shows each lane with its hook, finality badge and a link into the lane', () => {
    render(<DeploymentsView param={null} />);
    expect(screen.getByRole('heading', { level: 1, name: 'On-chain deployments' })).toBeInTheDocument();
    expect(screen.getByText('3/3 lanes verified')).toBeInTheDocument();
    expect(screen.getByText('90/90 receipts finalized')).toBeInTheDocument();
    for (const lane of DEPLOYMENTS.lanes) {
      const card = screen.getByRole('heading', { name: lane.name, level: 3 }).closest('li')!;
      expect(within(card).getByText('30/30 finalized')).toBeInTheDocument();
      expect(within(card).getByRole('link', { name: new RegExp(`EnsembleHook ${lane.hook.address}`) })).toHaveAttribute('href', `${lane.explorer}/address/${lane.hook.address}`);
      expect(within(card).getByRole('link', { name: /Inspect all 30 transactions/ })).toHaveAttribute('href', `#/deployments/${lane.lane}`);
    }
  });

  it('builds the lifecycle matrix from phase evidence and links the first transaction of each phase', () => {
    render(<DeploymentsView param={null} />);
    const matrix = screen.getByRole('table', { name: /Lifecycle phase evidence per chain/ });
    expect(within(matrix).getAllByRole('row')).toHaveLength(DEPLOYMENTS.phases.length + 1);
    const lane = DEPLOYMENTS.lanes[1]!;
    const apply = lane.transactions.find((tx) => tx.stage === 'apply')!;
    expect(within(matrix).getByRole('link', { name: new RegExp(`${lane.name} Allocate five ranges, first transaction ${apply.hash}`) })).toHaveAttribute('href', `${lane.explorer}/tx/${apply.hash}`);
  });

  it('marks a phase with an unfinalized receipt instead of showing it as complete', () => {
    const data = withLane((copy) => { copy.lanes[0]!.transactions.find((tx) => tx.stage === 'apply')!.finalized = false; });
    render(<DeploymentsView param={null} data={data} />);
    expect(screen.getByRole('link', { name: /not all finalized, Ethereum Sepolia Allocate five ranges/ })).toBeInTheDocument();
  });

  it('compares lanes side by side with exact chain IDs and gas totals', () => {
    render(<DeploymentsView param={null} />);
    const table = screen.getByRole('table', { name: /Three independent deployments/ });
    for (const lane of DEPLOYMENTS.lanes) {
      expect(within(table).getByText(String(lane.chainId))).toBeInTheDocument();
      expect(within(table).getByText(lane.totals.gasUsed.toLocaleString('en-US'))).toBeInTheDocument();
    }
  });

  for (const lane of DEPLOYMENTS.lanes) {
    it(`renders every ${lane.name} contract, role and transaction with explorer links`, () => {
      render(<DeploymentsView param={lane.lane} />);
      expect(screen.getByRole('heading', { level: 2, name: lane.name })).toBeInTheDocument();
      const contracts = screen.getByRole('region', { name: `${lane.name} contracts` });
      for (const contract of lane.contracts) {
        expect(within(contracts).getByRole('link', { name: new RegExp(contract.address, 'i') })).toHaveAttribute('href', `${lane.explorer}/address/${contract.address}`);
      }
      for (const role of lane.roles) expect(within(contracts).getByRole('link', { name: new RegExp(role.address) })).toBeInTheDocument();
      expect(within(contracts).getAllByText('Testnet mock')).toHaveLength(2);
      for (const tx of lane.transactions) {
        expect(screen.getByRole('link', { name: new RegExp(`${tx.label.replace(/[()]/g, '.')} ${tx.hash}`) })).toHaveAttribute('href', `${lane.explorer}/tx/${tx.hash}`);
      }
      expect(screen.getAllByRole('button', { name: /, details$/ })).toHaveLength(30);
      expect(screen.getByText(/finalize reason/)).toHaveTextContent('OBSERVATION_COMPLETE');
      expect(screen.getByText(`[${lane.epoch.elapsedSeconds.join(', ')}]`, { selector: 'dd > code' })).toBeInTheDocument();
    });
  }

  it('expands a transaction to show its full hash, block and gas', () => {
    const lane = DEPLOYMENTS.lanes[0]!;
    const tx = lane.transactions.find((entry) => entry.stage === 'finalize')!;
    render(<DeploymentsView param={lane.lane} />);
    const toggle = screen.getByRole('button', { name: /Score epoch, update weights, details/ });
    expect(toggle).toHaveAttribute('aria-expanded', 'false');
    fireEvent.click(toggle);
    expect(toggle).toHaveAttribute('aria-expanded', 'true');
    const detail = document.getElementById(toggle.getAttribute('aria-controls')!)!;
    expect(detail).toBeVisible();
    expect(within(detail).getByText(tx.hash)).toBeInTheDocument();
    expect(within(detail).getByText(tx.gasUsed.toLocaleString('en-US'))).toBeInTheDocument();
  });

  it('jumps to a lifecycle phase from the stage strip and focuses its heading', () => {
    const lane = DEPLOYMENTS.lanes[2]!;
    render(<DeploymentsView param={lane.lane} />);
    const strip = screen.getByRole('navigation', { name: `Jump to a lifecycle phase on ${lane.name}` });
    fireEvent.click(within(strip).getByRole('button', { name: /Observe tick time/ }));
    expect(screen.getByRole('heading', { level: 4, name: /Observe tick time/ })).toHaveFocus();
  });

  it('explains an unknown lane instead of rendering an empty page', () => {
    render(<DeploymentsView param="polygon-amoy" />);
    expect(screen.getByText(/No retained lane is called/)).toHaveTextContent('polygon-amoy');
  });

  it('always shows the testnet boundaries', () => {
    render(<DeploymentsView param={null} />);
    expect(screen.getByRole('complementary', { name: 'Testnet boundaries' })).toHaveTextContent(/disposable mintable mocks/);
  });
});
