import { afterEach, describe, expect, it } from 'vitest';
import { cleanup, render, screen, within } from '@testing-library/react';
import { RESEARCH } from '../data/research';
import { ResearchView } from '../site/research/ResearchView';
import { InlineMarkdown, resolveDocLink, tokenize } from '../site/ui/InlineMarkdown';

afterEach(cleanup);

describe('research view', () => {
  it('renders all 24 sources with their README links opening safely in a new tab', () => {
    render(<ResearchView param={null} />);
    expect(screen.getByRole('heading', { level: 1, name: 'Research foundations' })).toBeInTheDocument();
    const cards = screen.getAllByRole('article');
    expect(cards).toHaveLength(24);
    for (const source of RESEARCH.sources) {
      const link = screen.getByRole('link', { name: `${source.title} (opens in a new tab)` });
      expect(link).toHaveAttribute('href', source.link.url);
      expect(link).toHaveAttribute('target', '_blank');
      expect(link).toHaveAttribute('rel', 'noreferrer');
    }
    expect(screen.getAllByText('Link verified')).toHaveLength(24);
  });

  it('filters by group from the route', () => {
    render(<ResearchView param="E" />);
    expect(screen.getAllByRole('article')).toHaveLength(7);
    expect(screen.getByRole('link', { name: /E\. Read and deliberately not adopted/ })).toHaveAttribute('aria-current', 'page');
    expect(screen.getAllByText('Why it is not in the runtime')).toHaveLength(7);
  });

  it('keeps each adopted source\u2019s non-claim and formula in the expandable detail', () => {
    render(<ResearchView param="A" />);
    const card = screen.getByRole('article', { name: /^A Decision-Theoretic Generalization of On-Line Learning/ });
    expect(within(card).getByText('We do NOT claim')).toBeInTheDocument();
    expect(within(card).getByText(/B_c\s+= \(1 - tau\)/)).toBeInTheDocument();
    expect(within(card).getByRole('link', { name: /^FixedPointScoring\.updatedWeights, _unnormalizedWeight, expWad/ })).toHaveAttribute('href', 'https://github.com/guglxni/ensemble-lp/blob/main/protocol/src/libraries/FixedPointScoring.sol');
  });

  it('renders the concept-to-code flow parsed from the README diagram', () => {
    render(<ResearchView param={null} />);
    const flows = screen.getByRole('table', { name: 'Concept-to-code flow from README' });
    expect(within(flows).getAllByRole('row')).toHaveLength(RESEARCH.flows.chains.length + 1);
    expect(within(flows).getAllByText('S = sum y_k ln(q_k / q0_k)').length).toBeGreaterThan(0);
  });
});

describe('inline markdown', () => {
  it('resolves README-relative links to the repository and keeps absolute links', () => {
    expect(resolveDocLink('MATH.md#42-logarithmic-occupancy-score')).toBe('https://github.com/guglxni/ensemble-lp/blob/main/MATH.md#42-logarithmic-occupancy-score');
    expect(resolveDocLink('deployments')).toBe('https://github.com/guglxni/ensemble-lp/tree/main/deployments');
    expect(resolveDocLink('#current-status')).toBe('https://github.com/guglxni/ensemble-lp/blob/main/README.md#current-status');
    expect(resolveDocLink('https://doi.org/10.1006/jcss.1997.1504')).toBe('https://doi.org/10.1006/jcss.1997.1504');
  });

  it('tokenises code, bold, emphasis and links with code labels', () => {
    expect(tokenize('a `x` **b** *c* [`d`](e.md)').map((token) => token.kind)).toEqual(['text', 'code', 'text', 'strong', 'text', 'em', 'text', 'link']);
  });

  it('never turns markup in source text into HTML', () => {
    const { container } = render(<p><InlineMarkdown source={'<img src=x onerror=alert(1)> **bold**'} /></p>);
    expect(container.querySelector('img')).toBeNull();
    expect(container).toHaveTextContent('<img src=x onerror=alert(1)> bold');
  });
});
