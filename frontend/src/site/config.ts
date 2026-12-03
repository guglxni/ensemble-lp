export const REPO_URL = 'https://github.com/guglxni/ensemble-lp';
export const PROJECT_ID = 'HK-UHI11-1317';
export const EVENT = 'UHI11';
export const TRACK = 'Active Management and Curation';

/** Repository file or directory on the default branch. Paths are repo-relative, optionally with a #fragment. */
export function repoFile(path: string): string {
  const clean = path.replace(/^\.?\//, '');
  const [file = '', fragment] = clean.split('#');
  const kind = /\.[a-z0-9]+$/i.test(file) || file === 'LICENSE' ? 'blob' : 'tree';
  return `${REPO_URL}/${kind}/main/${file}${fragment ? `#${fragment}` : ''}`;
}

export function hostedDemoBuild(): boolean {
  return import.meta.env.VITE_HOSTED_DEMO === 'true';
}

export function configuredHostedUrl(): string | null {
  const value = import.meta.env.VITE_HOSTED_URL;
  if (typeof value !== 'string' || !value.trim()) return null;
  try {
    const url = new URL(value.trim());
    return url.protocol === 'https:' || url.protocol === 'http:' ? url.origin : null;
  } catch {
    return null;
  }
}

export type RuntimeEnvironment = 'local' | 'hosted' | 'preview';

const LOCAL_HOSTS = new Set(['localhost', '127.0.0.1', '[::1]', '::1']);

export function runtimeEnvironment(location: Pick<Location, 'hostname'> = window.location): RuntimeEnvironment {
  if (LOCAL_HOSTS.has(location.hostname)) return 'local';
  return hostedDemoBuild() ? 'hosted' : 'preview';
}

/** The public URL of the hosted synthetic demo: explicit config first, then this origin when this build is the hosted one. */
export function hostedDemoUrl(location: Pick<Location, 'origin'> = window.location): string | null {
  return configuredHostedUrl() ?? (hostedDemoBuild() ? location.origin : null);
}

export const DOCS = {
  readme: repoFile('README.md'),
  testnet: repoFile('docs/TESTNET.md'),
  math: repoFile('MATH.md'),
  architecture: repoFile('ARCHITECTURE.md'),
  security: repoFile('SECURITY.md'),
  evidence: repoFile('docs/EVIDENCE.md'),
  reproduce: repoFile('docs/REPRODUCE.md'),
  researchFoundations: repoFile('docs/RESEARCH-FOUNDATIONS.md'),
  researchLinkCheck: repoFile('docs/RESEARCH-LINK-CHECK.md'),
  apiContract: repoFile('docs/development/API-CONTRACT.md'),
  uiux: repoFile('UI-UX.md'),
  license: repoFile('LICENSE'),
  deployments: repoFile('deployments'),
  frontendDesign: repoFile('docs/FRONTEND-REDESIGN.md'),
  judgeGuide: repoFile('docs/JUDGE_GUIDE.md'),
  liveSystem: repoFile('docs/LIVE_SYSTEM.md'),
} as const;
