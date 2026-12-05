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

/** The public URL of the hosted demo: explicit config first, then this origin when this build is the hosted one. */
export function hostedDemoUrl(location: Pick<Location, 'origin'> = window.location): string | null {
  return configuredHostedUrl() ?? (hostedDemoBuild() ? location.origin : null);
}

/** Same-host documents. Keys are repo paths; values are the paths the footer and doc links use. */
export const HOSTED_DOCS = {
  'README.md': '/docs/README.md',
  'MATH.md': '/docs/MATH.md',
  'SECURITY.md': '/docs/SECURITY.md',
  'ARCHITECTURE.md': '/docs/ARCHITECTURE.md',
  'LICENSE': '/docs/LICENSE',
  'UI-UX.md': '/docs/UI-UX.md',
  'docs/agents/RESEARCH-STACK-IMPLEMENTATION-PLAN.md': '/docs/agents/RESEARCH-STACK-IMPLEMENTATION-PLAN.md',
  'docs/agents/NEXT-ENHANCEMENTS-CODING-GUIDE.md': '/docs/agents/NEXT-ENHANCEMENTS-CODING-GUIDE.md',
  'docs/RESEARCH-STUDIO.md': '/docs/RESEARCH-STUDIO.md',
  'docs/JUDGE_GUIDE.md': '/docs/JUDGE_GUIDE.md',
  'docs/LIVE_SYSTEM.md': '/docs/LIVE_SYSTEM.md',
  'docs/TESTNET.md': '/docs/TESTNET.md',
  'docs/EVIDENCE.md': '/docs/EVIDENCE.md',
  'docs/REPRODUCE.md': '/docs/REPRODUCE.md',
  'docs/RESEARCH-FOUNDATIONS.md': '/docs/RESEARCH-FOUNDATIONS.md',
  'docs/RESEARCH-LINK-CHECK.md': '/docs/RESEARCH-LINK-CHECK.md',
  'docs/FRONTEND-BACKEND-MAPPING.md': '/docs/FRONTEND-BACKEND-MAPPING.md',
  'docs/development/API-CONTRACT.md': '/docs/development/API-CONTRACT.md',
  'docs/README.md': '/docs/guides/README.md',
} as const;

export function hostedDocHref(path: string): string | null {
  const clean = path.replace(/^\.?\//, '');
  const [file = '', fragment] = clean.split('#');
  const mapped = HOSTED_DOCS[file as keyof typeof HOSTED_DOCS];
  if (!mapped) return null;
  return fragment ? `${mapped}#${fragment}` : mapped;
}

export const DOCS = {
  readme: HOSTED_DOCS['README.md'],
  testnet: HOSTED_DOCS['docs/TESTNET.md'],
  math: HOSTED_DOCS['MATH.md'],
  architecture: HOSTED_DOCS['ARCHITECTURE.md'],
  security: HOSTED_DOCS['SECURITY.md'],
  evidence: HOSTED_DOCS['docs/EVIDENCE.md'],
  reproduce: HOSTED_DOCS['docs/REPRODUCE.md'],
  researchFoundations: HOSTED_DOCS['docs/RESEARCH-FOUNDATIONS.md'],
  researchLinkCheck: HOSTED_DOCS['docs/RESEARCH-LINK-CHECK.md'],
  apiContract: HOSTED_DOCS['docs/development/API-CONTRACT.md'],
  uiux: HOSTED_DOCS['UI-UX.md'],
  license: HOSTED_DOCS['LICENSE'],
  deployments: repoFile('deployments'),
  frontendDesign: HOSTED_DOCS['UI-UX.md'],
  judgeGuide: HOSTED_DOCS['docs/JUDGE_GUIDE.md'],
  liveSystem: HOSTED_DOCS['docs/LIVE_SYSTEM.md'],
} as const;
