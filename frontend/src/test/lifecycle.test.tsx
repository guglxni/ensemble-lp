import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { afterEach, describe, expect, it } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { CANONICAL_AGGREGATE, LIFECYCLE, PARAMETERS, WORKED_OBSERVED, WORKED_SCORES, WORKED_WEIGHTS } from '../site/lifecycle';
import { HowItWorks } from '../site/landing/HowItWorks';
import { STORY } from '../site/landing/Sections';

const repo = resolve(process.cwd(), '..');
const read = (path: string) => readFileSync(resolve(repo, path), 'utf8');
const squash = (text: string) => text.replace(/\s+/g, ' ');

afterEach(cleanup);

describe('lifecycle copy provenance', () => {
  const readme = squash(read('README.md'));

  it('quotes every formula verbatim from README.md', () => {
    for (const stage of LIFECYCLE) for (const line of stage.formula) expect(readme).toContain(squash(line));
    expect(readme).toContain(squash(PARAMETERS));
  });

  it('quotes the curator entry points from the Solidity source', () => {
    const controller = read('protocol/src/EnsembleEpochController.sol');
    for (const stage of LIFECYCLE.filter((entry) => entry.call)) expect(controller).toContain(stage.call!.replace(/ external$/, ''));
  });

  it('uses only the worked fixture numbers printed in the README', () => {
    expect(readme).toContain(`[${CANONICAL_AGGREGATE.join(', ')}]`);
    expect(readme).toContain(`[${WORKED_OBSERVED.join(', ')}]`);
    expect(readme).toContain(`Alice scores \`${WORKED_SCORES.alice}\` and Bob \`${WORKED_SCORES.bob}\``);
    expect(readme).toContain(`${WORKED_WEIGHTS.before.join(' / ')} → ${WORKED_WEIGHTS.after.join(' / ')}`);
  });

  it('uses the DESIGN.md shared example for the Alice story', () => {
    const design = read('DESIGN.md');
    const row = (label: string, values: readonly string[]) => expect(design).toContain(`| ${label} | ${values.join(' | ')} |`);
    row('A initial', STORY.aliceBefore);
    row('A deliberately edited', STORY.aliceAfter);
    row('B unchanged', STORY.bob);
    row('Expected 50/50 ensemble before change', STORY.targetBefore);
    row('Expected 50/50 ensemble after change', STORY.targetAfter);
  });

  it('covers the seven requested stages in protocol order', () => {
    expect(LIFECYCLE.map((stage) => stage.name)).toEqual(['Commit', 'Reveal', 'Aggregate', 'Allocate five ranges', 'Observe tick time', 'Score', 'Update weights']);
  });
});

describe('how-it-works stepper', () => {
  it('implements a keyboard tab pattern with one selected step', () => {
    render(<HowItWorks />);
    const tabs = screen.getAllByRole('tab');
    expect(tabs).toHaveLength(7);
    expect(tabs[0]).toHaveAttribute('aria-selected', 'true');
    expect(tabs.filter((tab) => tab.getAttribute('tabindex') === '0')).toHaveLength(1);
    fireEvent.keyDown(tabs[0]!, { key: 'ArrowDown' });
    expect(tabs[1]).toHaveAttribute('aria-selected', 'true');
    expect(tabs[1]).toHaveFocus();
    fireEvent.keyDown(tabs[1]!, { key: 'End' });
    expect(tabs[6]).toHaveAttribute('aria-selected', 'true');
    fireEvent.keyDown(tabs[6]!, { key: 'ArrowDown' });
    expect(tabs[0]).toHaveAttribute('aria-selected', 'true');
  });

  it('shows the formula and the testnet evidence for the selected step', () => {
    render(<HowItWorks />);
    fireEvent.click(screen.getByRole('tab', { name: 'Observe tick time' }));
    const panel = screen.getByRole('tabpanel');
    expect(panel).toHaveTextContent('y_k = elapsedSeconds_k / T');
    expect(panel).toHaveTextContent('On 3/3 testnets');
    expect(panel).toHaveTextContent('3 tx per lane');
    expect(screen.getByRole('img', { name: /Measured elapsed seconds on Ethereum Sepolia: 0, 0, 420, 0, 0 of 420/ })).toBeInTheDocument();
  });

  it('labels the score and weight examples as a worked README example', () => {
    render(<HowItWorks />);
    fireEvent.click(screen.getByRole('tab', { name: 'Update weights' }));
    expect(screen.getByText('Worked example from the README')).toBeInTheDocument();
    expect(screen.queryByText(/synthetic/i)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('tab', { name: 'Score' }));
    expect(screen.getByText(/Relative log score measures forecast calibration, not LP return/)).toBeInTheDocument();
    expect(screen.queryByText(/synthetic/i)).not.toBeInTheDocument();
  });
});
