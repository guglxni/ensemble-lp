import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';

const read = (path: string) => readFileSync(resolve(process.cwd(), path), 'utf8');

describe('authoritative TypeScript module policy', () => {
  it('typechecks the app and Vite config without emitting in-source JavaScript', () => {
    const manifest = JSON.parse(read('package.json')) as { scripts: Record<string, string> };
    const tsconfig = JSON.parse(read('tsconfig.json')) as {
      compilerOptions: { noEmit?: boolean };
      include: string[];
      references?: unknown[];
    };

    expect(manifest.scripts.typecheck).toBe('tsc --noEmit --pretty false');
    expect(manifest.scripts.dev).toBe('vite --config vite.config.ts --host 127.0.0.1');
    expect(manifest.scripts.build).toBe('tsc --noEmit --pretty false && vite build --config vite.config.ts');
    expect(manifest.scripts.test).toBe('vitest --config vite.config.ts');
    expect(tsconfig.compilerOptions.noEmit).toBe(true);
    expect(tsconfig.include).toContain('src');
    expect(tsconfig.include).toContain('vite.config.ts');
    expect(tsconfig.references).toBeUndefined();
  });

  it('resolves TypeScript before generated JavaScript and collects only TS tests', () => {
    const config = read('vite.config.ts');
    expect(config).toContain("extensions: ['.ts', '.tsx', '.json']");
    expect(config).toContain("include: ['src/**/*.test.ts', 'src/**/*.test.tsx']");
    expect(config).toContain("'**/*.test.js'");
    expect(config).toContain("'**/*.test.jsx'");
  });
});
