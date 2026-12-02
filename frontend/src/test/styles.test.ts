import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';

describe('phone layout contract', () => {
  it('stacks each five-bin editor into one readable column at 640px and below', () => {
    const css = readFileSync(resolve(process.cwd(), 'src/styles/app.css'), 'utf8');
    const phoneStart = css.indexOf('@media (max-width: 640px)');
    const phoneEnd = css.indexOf('@media (prefers-reduced-motion', phoneStart);
    const phone = css.slice(phoneStart, phoneEnd);
    const binRule = /\.bin-fields\s*\{([^}]*)\}/.exec(phone);

    expect(phoneStart).toBeGreaterThanOrEqual(0);
    expect(binRule?.[1]).toContain('grid-template-columns: 1fr');
    expect(binRule?.[1]).toContain('gap: 7px');
    expect(phone).toMatch(/\.field input\s*\{[^}]*height: 44px/);
  });
});
