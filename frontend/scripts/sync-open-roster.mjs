#!/usr/bin/env node
// Copies the open-roster ABI and deployment addresses from the sibling worktree into
// src/live/openRoster.generated.ts. Missing files stay null. This script never invents an address.
//
//   node scripts/sync-open-roster.mjs
//   ENSEMBLELP_OPEN_ROOT=/path/to/ensemble-lp-open node scripts/sync-open-roster.mjs --check
import { existsSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
export const FRONTEND_ROOT = resolve(HERE, '..');
export const OUTPUT = join(FRONTEND_ROOT, 'src', 'live', 'openRoster.generated.ts');
const ADDRESS = /^0x[0-9a-fA-F]{40}$/;
const BYTES32 = /^0x[0-9a-fA-F]{64}$/;
const LANES = [
  { slug: 'ethereum-sepolia', chainId: 11155111 },
  { slug: 'base-sepolia', chainId: 84532 },
  { slug: 'unichain-sepolia', chainId: 1301 },
];

function openRoot() {
  return resolve(process.env.ENSEMBLELP_OPEN_ROOT ?? join(FRONTEND_ROOT, '..', '..', 'ensemble-lp-open'));
}

function walk(value, visit, depth = 0) {
  if (!value || typeof value !== 'object' || depth > 8) return;
  if (Array.isArray(value)) {
    for (const item of value) walk(item, visit, depth + 1);
    return;
  }
  for (const [key, child] of Object.entries(value)) {
    visit(key, child);
    walk(child, visit, depth + 1);
  }
}

function firstKeyed(root, keys, accept) {
  let found = null;
  walk(root, (key, child) => {
    if (found !== null) return;
    if (keys.includes(key) && accept(child)) found = child;
  });
  return found;
}

function addressFor(root, keys) {
  const direct = firstKeyed(root, keys, (value) => typeof value === 'string' && ADDRESS.test(value));
  if (typeof direct === 'string') return direct;
  let found = null;
  walk(root, (key, child) => {
    if (found || !child || typeof child !== 'object' || Array.isArray(child)) return;
    const name = String(child.name ?? child.role ?? child.id ?? key).toLowerCase();
    if (!keys.some((role) => name === role.toLowerCase())) return;
    if (typeof child.address === 'string' && ADDRESS.test(child.address)) found = child.address;
  });
  return found;
}

function bytes32For(root, keys) {
  const value = firstKeyed(root, keys, (item) => typeof item === 'string' && BYTES32.test(item));
  return typeof value === 'string' ? value : null;
}

function numberFor(root, keys) {
  const value = firstKeyed(root, keys, (item) => typeof item === 'number' && Number.isFinite(item));
  if (typeof value === 'number') return value;
  const text = firstKeyed(root, keys, (item) => typeof item === 'string' && /^\d+$/.test(item));
  return typeof text === 'string' ? Number(text) : null;
}

function readReady(root) {
  const candidates = [join(root, 'deployments', 'DEMO-DEPLOYMENTS-READY'), join(root, 'deployments', 'DEMO-DEPLOYMENTS-READY.json')];
  for (const path of candidates) {
    if (!existsSync(path)) continue;
    if (statSync(path).isDirectory()) {
      const file = readdirSync(path).filter((name) => name.endsWith('.json')).sort()[0];
      if (!file) continue;
      const jsonPath = join(path, file);
      return { json: readJson(jsonPath), source: relative(root, jsonPath) };
    }
    return { json: readJson(path), source: relative(root, path) };
  }
  return null;
}

function readyNode(manifest, slug) {
  if (!manifest || typeof manifest !== 'object') return null;
  if (manifest[slug] && typeof manifest[slug] === 'object') return manifest[slug];
  const lanes = manifest.lanes;
  if (lanes && typeof lanes === 'object' && !Array.isArray(lanes) && lanes[slug]) return lanes[slug];
  if (Array.isArray(lanes)) return lanes.find((lane) => lane && (lane.lane === slug || lane.slug === slug || lane.chain === slug)) ?? null;
  return null;
}

function readJson(path) {
  if (!existsSync(path)) return null;
  return JSON.parse(readFileSync(path, 'utf8'));
}

function abiList(dir) {
  if (!existsSync(dir)) return [];
  return readdirSync(dir)
    .filter((name) => name.endsWith('.json'))
    .map((name) => {
      const json = JSON.parse(readFileSync(join(dir, name), 'utf8'));
      const abi = Array.isArray(json) ? json : json.abi;
      return Array.isArray(abi) ? { name, abi } : null;
    })
    .filter(Boolean);
}

function hasFunction(abi, name, mutability = null) {
  return abi.some((item) => item.type === 'function' && item.name === name && (mutability === null || item.stateMutability === mutability));
}

function pickAbi(entries, score) {
  return [...entries].sort((a, b) => score(b) - score(a) || a.name.localeCompare(b.name)).find((entry) => score(entry) > 0)?.abi ?? [];
}

export function collect(root = openRoot()) {
  const spec = join(root, 'docs', 'OPEN-ROSTER-SPEC.md');
  const abiDir = join(root, 'protocol', 'abi', 'open');
  const entries = abiList(abiDir);
  const hookAbi = pickAbi(entries, (entry) => {
    let score = 0;
    if (hasFunction(entry.abi, 'commit')) score += 4;
    if (hasFunction(entry.abi, 'reveal')) score += 4;
    if (hasFunction(entry.abi, 'getState')) score += 4;
    if (/hook/i.test(entry.name)) score += 1;
    return score >= 8 ? score : 0;
  });
  const routerAbi = pickAbi(entries, (entry) => {
    const swaps = entry.abi.filter((item) => item.type === 'function' && /swap/i.test(item.name) && item.stateMutability !== 'view' && item.stateMutability !== 'pure');
    if (!swaps.length) return 0;
    return swaps.length + (/router|swap/i.test(entry.name) ? 2 : 0);
  });
  const deployments = {};
  for (const lane of LANES) {
    const deploymentPath = join(root, 'deployments', lane.slug, 'open-roster', 'deployment.json');
    const routerPath = join(root, 'deployments', lane.slug, 'public-router', 'summary.json');
    const deployment = readJson(deploymentPath);
    const routerSummary = readJson(routerPath);
    const routerFromSummary = routerSummary ? addressFor(routerSummary, ['publicSwapRouter', 'publicRouter', 'swapRouter']) : null;
    const routerFromDeployment = deployment ? addressFor(deployment, ['publicSwapRouter', 'publicRouter', 'swapRouter']) : null;
    const judge = deployment && deployment.judgeEpoch && typeof deployment.judgeEpoch === 'object' ? deployment.judgeEpoch : null;
    const judgeNumber = (key) => {
      if (!judge || !(key in judge)) return null;
      const value = judge[key];
      if (typeof value === 'number' && Number.isFinite(value)) return value;
      if (typeof value === 'string' && /^\d+$/.test(value)) return Number(value);
      return null;
    };
    deployments[lane.slug] = {
      chainId: lane.chainId,
      hook: deployment ? addressFor(deployment, ['hook', 'openHook', 'openRosterHook', 'ensembleHook']) : null,
      publicRouter: routerFromSummary ?? routerFromDeployment,
      poolManager: deployment ? addressFor(deployment, ['poolManager']) : null,
      poolId: deployment ? bytes32For(deployment, ['poolId']) : null,
      token0: deployment ? addressFor(deployment, ['token0', 'currency0']) : null,
      token1: deployment ? addressFor(deployment, ['token1', 'currency1']) : null,
      epoch: judgeNumber('epoch'),
      commitDeadline: judgeNumber('commitDeadline'),
      revealDeadline: judgeNumber('revealDeadline'),
      observationEndsAt: judgeNumber('observationEndsAt'),
      deploymentSource: deployment ? relative(root, deploymentPath) : null,
      routerSource: routerFromSummary ? relative(root, routerPath) : routerFromDeployment ? relative(root, deploymentPath) : null,
    };
  }
  const ready = readReady(root);
  if (ready) {
    for (const lane of LANES) {
      const node = readyNode(ready.json, lane.slug);
      if (!node) continue;
      const current = deployments[lane.slug];
      const hook = current.hook ?? addressFor(node, ['hook', 'openHook', 'openRosterHook', 'ensembleHook']);
      const router = current.publicRouter ?? addressFor(node, ['publicSwapRouter', 'publicRouter', 'swapRouter', 'router']);
      deployments[lane.slug] = {
        ...current,
        hook,
        publicRouter: router,
        poolManager: current.poolManager ?? addressFor(node, ['poolManager']),
        poolId: current.poolId ?? bytes32For(node, ['poolId']),
        token0: current.token0 ?? addressFor(node, ['token0', 'currency0']),
        token1: current.token1 ?? addressFor(node, ['token1', 'currency1']),
        epoch: current.epoch ?? numberFor(node, ['epoch']),
        commitDeadline: current.commitDeadline ?? numberFor(node, ['commitDeadline']),
        revealDeadline: current.revealDeadline ?? numberFor(node, ['revealDeadline']),
        observationEndsAt: current.observationEndsAt ?? numberFor(node, ['observationEndsAt']),
        deploymentSource: current.deploymentSource ?? (hook ? ready.source : null),
        routerSource: current.routerSource ?? (router ? ready.source : null),
      };
    }
  }
  const specFound = existsSync(spec);
  const anyDeployment = Object.values(deployments).some((lane) => lane.deploymentSource || lane.routerSource);
  const named = Object.values(deployments).filter((lane) => lane.hook).length;
  const note = specFound
    ? `Bound to docs/OPEN-ROSTER-SPEC.md and protocol/abi/open. ${named} lane${named === 1 ? '' : 's'} have a hook address copied from deployment json. Empty fields were not invented.`
    : 'docs/OPEN-ROSTER-SPEC.md was not on disk. Address fields are empty. No address was invented.';
  return {
    meta: { present: specFound || hookAbi.length > 0 || routerAbi.length > 0 || anyDeployment, specFound, hookAbiFound: hookAbi.length > 0, routerAbiFound: routerAbi.length > 0, note },
    hookAbi,
    routerAbi,
    deployments,
  };
}

function renderAbi(name, abi) {
  return `export const ${name} = ${JSON.stringify(abi)} as const;`;
}

export function render(collected) {
  const lanes = Object.entries(collected.deployments).map(([slug, lane]) => `  ${JSON.stringify(slug)}: ${JSON.stringify(lane, null, 2).replace(/\n/g, '\n  ')},`).join('\n');
  return `// GENERATED by frontend/scripts/sync-open-roster.mjs. Do not edit.
import type { OpenDeploymentFields, OpenRosterMeta } from './openRosterTypes';

export const openRosterMeta: OpenRosterMeta = ${JSON.stringify(collected.meta, null, 2)};

${renderAbi('openHookAbi', collected.hookAbi)}

${renderAbi('publicRouterAbi', collected.routerAbi)}

export const openRosterDeployments: { 'ethereum-sepolia': OpenDeploymentFields; 'base-sepolia': OpenDeploymentFields; 'unichain-sepolia': OpenDeploymentFields } = {
${lanes}
};
`;
}

function main() {
  const text = render(collect());
  const current = existsSync(OUTPUT) ? readFileSync(OUTPUT, 'utf8') : '';
  if (process.argv.includes('--check')) {
    if (current !== text) {
      console.error('src/live/openRoster.generated.ts is out of date with the open-roster worktree');
      process.exit(1);
    }
    console.log('src/live/openRoster.generated.ts matches the open-roster worktree');
    return;
  }
  writeFileSync(OUTPUT, text);
  console.log(`synced ${relative(FRONTEND_ROOT, OUTPUT)}`);
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main();
