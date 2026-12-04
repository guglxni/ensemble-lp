#!/usr/bin/env node
// Generates frontend/src/data/research.ts and frontend/src/data/status.ts from README.md and docs/RESEARCH-LINK-CHECK.md.
// No paper, link, number or status is typed by hand: every field is parsed from those two documents.
//
//   node scripts/sync-research.mjs           write the generated modules
//   node scripts/sync-research.mjs --check   exit 1 if a committed module differs from the documents
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
export const FRONTEND_ROOT = resolve(HERE, '..');
export const REPO_ROOT = resolve(FRONTEND_ROOT, '..');
export const RESEARCH_OUTPUT = join(FRONTEND_ROOT, 'src', 'data', 'research.ts');
export const STATUS_OUTPUT = join(FRONTEND_ROOT, 'src', 'data', 'status.ts');

function section(text, startHeading, endHeading) {
  const start = text.indexOf(startHeading);
  if (start < 0) throw new Error(`missing heading: ${startHeading}`);
  const end = endHeading ? text.indexOf(endHeading, start + startHeading.length) : -1;
  return text.slice(start, end < 0 ? undefined : end);
}

function cells(line) {
  const trimmed = line.trim();
  if (!trimmed.startsWith('|')) return null;
  const parts = [];
  let current = '';
  let depth = 0;
  for (const char of trimmed.slice(1, trimmed.endsWith('|') ? -1 : undefined)) {
    if (char === '[' || char === '(') depth += 1;
    if (char === ']' || char === ')') depth = Math.max(0, depth - 1);
    if (char === '|' && depth === 0) {
      parts.push(current.trim());
      current = '';
    } else current += char;
  }
  parts.push(current.trim());
  return parts;
}

function tableRows(block) {
  const rows = [];
  const lines = block.split('\n');
  for (let i = 0; i < lines.length; i += 1) {
    const header = cells(lines[i]);
    const divider = lines[i + 1]?.trim() ?? '';
    if (!header || !/^\|[\s|:-]+\|$/.test(divider)) continue;
    let j = i + 2;
    const body = [];
    while (j < lines.length && cells(lines[j])) {
      body.push(cells(lines[j]));
      j += 1;
    }
    rows.push({ header, body, start: i, end: j });
    i = j;
  }
  return rows;
}

function markdownLink(cell) {
  const match = /\[([^\]]+)\]\(([^)\s]+)\)/.exec(cell);
  if (!match) throw new Error(`no link in cell: ${cell}`);
  return { label: match[1], url: match[2] };
}

function titleCell(cell) {
  const match = /^\*([^*]+)\*\s*(.*)$/.exec(cell.trim());
  if (!match) return { title: cell.trim(), note: null };
  return { title: match[1].trim(), note: match[2].replace(/^[,;]\s*/, '').replace(/^\((.*)\)$/, '$1').trim() || null };
}

const GROUP_HEADINGS = [
  { id: 'A', marker: '**A. Forecasting core' },
  { id: 'B', marker: '**B. Uniswap protocol designs' },
  { id: 'C', marker: '**C. LP economics' },
  { id: 'D', marker: '**D. Accounting and vault standards' },
];

function groupTitle(line) {
  const match = /^\*\*[A-E]\.\s+(.+?)\s*\((.+)\)\*\*$/.exec(line.trim());
  if (!match) throw new Error(`unexpected group heading: ${line}`);
  return { title: match[1], scope: match[2] };
}

function parseBullets(body) {
  const fields = [];
  let current = null;
  for (const line of body.split('\n')) {
    const bullet = /^- \*\*(.+?):?\*\*:?\s*(.*)$/.exec(line);
    if (bullet) {
      current = { label: bullet[1].replace(/:$/, ''), lines: [bullet[2]] };
      fields.push(current);
    } else if (current && (line.startsWith('  ') || line.trim() === '')) current.lines.push(line.startsWith('  ') ? line.slice(2) : line);
    else if (current && line.trim()) current = null;
  }
  return fields.map(({ label, lines }) => {
    const text = [];
    const code = [];
    let inCode = false;
    for (const line of lines) {
      if (line.trim().startsWith('```')) {
        inCode = !inCode;
        continue;
      }
      if (inCode) code.push(line.replace(/\s+$/, ''));
      else if (line.trim()) text.push(line.trim());
    }
    return { label, text: text.join(' '), formula: code.length ? code.join('\n') : null };
  });
}

function parseDetails(researchSection) {
  const details = new Map();
  const parts = researchSection.split(/\n#### /).slice(1);
  for (const part of parts) {
    const [headingLine, ...rest] = part.split('\n');
    const body = rest.join('\n').split(/\n### /)[0];
    const link = /\[\*?(.+?)\*?\]\(([^)\s]+)\)/.exec(body);
    if (!link) throw new Error(`no source link under #### ${headingLine}`);
    const intro = body.split('\n').find((line) => line.startsWith('['))?.trim() ?? '';
    details.set(link[2], { heading: headingLine.trim(), intro, fields: parseBullets(body) });
  }
  return details;
}

function parseLinkCheck(text) {
  const checks = new Map();
  for (const table of tableRows(text)) {
    const head = table.header.join('|');
    for (const row of table.body) {
      if (head.startsWith('arXiv ID')) {
        const url = row[1].replace(/^<|>$/g, '');
        checks.set(url, { method: 'arXiv abstract page', http: row[2], observedTitle: row[3], year: row[5], titleMatch: row[6] === 'yes', note: null });
      } else if (head.startsWith('DOI')) {
        const { url } = markdownLink(row[0]);
        const publisher = row[2];
        checks.set(url, {
          method: 'doi.org first hop + Crossref',
          http: `doi.org ${row[1]} · Crossref ${row[3]}`,
          observedTitle: row[4],
          year: row[5],
          titleMatch: row[6] === 'yes',
          note: publisher.startsWith('403') ? 'Publisher page returns 403 to scripted requests; identity from the Crossref record.' : null,
        });
      } else if (head.startsWith('Source')) {
        const url = row[1].replace(/^<|>$/g, '');
        // Observed page titles can themselves contain " | ", so the match verdict is always the last cell.
        checks.set(url, { method: 'Direct fetch', http: row[2], observedTitle: row.slice(3, -1).join(' | '), year: null, titleMatch: row.at(-1) === 'yes', note: null });
      }
    }
  }
  const summary = section(text, '## Summary', null)
    .split('\n')
    .filter((line) => line.startsWith('- '))
    .map((line) => line.slice(2).trim());
  const generated = /^Generated (\d{4}-\d{2}-\d{2})/m.exec(text)?.[1] ?? null;
  return { checks, summary, generated };
}

function parseFlows(researchSection) {
  const mermaid = /### Concept-to-code flow[\s\S]*?```mermaid\n([\s\S]*?)```/.exec(researchSection)?.[1];
  if (!mermaid) throw new Error('missing concept-to-code mermaid block');
  const nodes = new Map();
  const groupOf = new Map();
  const groupTitles = new Map();
  let group = null;
  for (const raw of mermaid.split('\n')) {
    const line = raw.trim();
    const sub = /^subgraph (\w+)\[(.+)\]$/.exec(line);
    if (sub) {
      group = sub[1];
      groupTitles.set(group, sub[2]);
      continue;
    }
    if (line === 'end') {
      group = null;
      continue;
    }
    const node = /^(\w+)\[(?:"(.+)"|(.+))\]$/.exec(line);
    if (node && group) {
      nodes.set(node[1], (node[2] ?? node[3]).split('<br/>').join(' · '));
      groupOf.set(node[1], group);
    }
  }
  const chains = mermaid
    .split('\n')
    .map((line) => line.trim())
    .filter((line) => line.includes('-->'))
    .map((line) => line.split('-->').map((id) => id.trim()));
  return {
    columns: [...groupTitles.entries()].map(([id, title]) => ({ id, title })),
    chains: chains.map((ids) => ids.map((id) => ({ id, column: groupOf.get(id), text: nodes.get(id) }))),
  };
}

export function buildResearch(readme, linkCheckText) {
  const research = section(readme, '## Research foundations: the papers behind EnsembleLP', '\n## Decide, then learn');
  const atGlance = section(research, '### The papers at a glance', '\n### Concept-to-code flow');
  const lines = atGlance.split('\n');
  const groups = [];
  const sources = [];
  const tables = tableRows(atGlance);
  for (const { id, marker } of GROUP_HEADINGS) {
    const at = lines.findIndex((line) => line.startsWith(marker));
    if (at < 0) throw new Error(`missing group ${id}`);
    const table = tables.find((candidate) => candidate.start > at);
    groups.push({ id, ...groupTitle(lines[at]) });
    for (const row of table.body) {
      const link = markdownLink(row[3]);
      sources.push({ group: id, ...titleCell(row[0]), authors: row[1], year: row[2], link, concept: row[4] });
    }
  }
  const notAdopted = section(research, '### E. Read and deliberately not adopted', '\n### Reading the evidence honestly');
  const eTable = tableRows(notAdopted)[0];
  groups.push({ id: 'E', title: 'Read and deliberately not adopted', scope: notAdopted.split('\n').find((line) => line.startsWith('Each of these'))?.trim() ?? '' });
  for (const row of eTable.body) {
    sources.push({ group: 'E', ...titleCell(row[0]), authors: row[1], year: row[2], link: markdownLink(row[3]), concept: row[4] });
  }
  const details = parseDetails(research);
  const { checks, summary, generated } = parseLinkCheck(linkCheckText);
  const enriched = sources.map((source, index) => {
    const detail = details.get(source.link.url) ?? null;
    const companion = detail ? [...detail.intro.matchAll(/\[([^\]]+)\]\((https:[^)\s]+)\)/g)].slice(1).map((match) => ({ label: match[1], url: match[2] })) : [];
    return {
      id: `${source.group}${String(index + 1).padStart(2, '0')}`,
      ...source,
      linkCheck: checks.get(source.link.url) ?? null,
      companions: companion.map((entry) => ({ ...entry, linkCheck: checks.get(entry.url) ?? null })),
      detail: detail ? { heading: detail.heading, fields: detail.fields } : null,
    };
  });
  const honesty = tableRows(section(research, '### Reading the evidence honestly', null))[0].body.map((row) => ({ label: row[0], meaning: row[1] }));
  const discipline = /The design follows a four-step discipline for every source: (.+?)\. The full register/.exec(research)?.[1] ?? null;
  return {
    groups,
    sources: enriched,
    flows: parseFlows(research),
    honesty,
    discipline,
    linkCheck: { generated, summary },
  };
}

export function buildStatus(readme) {
  const current = section(readme, '## Current status', '\n## Architecture');
  const rows = tableRows(current)[0].body.map((row) => ({ area: row[0], state: row[1], evidence: row[2] }));
  const suites = rows.find((row) => row.area === 'Recorded test suites')?.state ?? '';
  const count = (pattern) => {
    const match = pattern.exec(suites);
    if (!match) throw new Error(`test-suite count not found: ${pattern}`);
    return Number(match[1].replace(/,/g, ''));
  };
  const vault = rows.find((row) => row.area === 'Integrated Vault demo')?.state ?? '';
  const mutations = /([\d,]+) executed (?:evidence mutations|cases) across (\d+) categories/.exec(vault);
  if (!mutations) throw new Error('mutation count not found');
  const testnet = section(readme, '## Live testnet deployment', '\n## Evidence and replay');
  const boundaries = /Honest boundaries: (.+?)\n/.exec(testnet)?.[1] ?? null;
  const evidence = section(readme, '## Evidence and replay', '\n## Integration and sponsor research');
  const paragraphs = evidence
    .split('\n\n')
    .slice(1)
    .map((block) => block.trim())
    .filter((block) => block && !block.startsWith('!') && !block.startsWith('```'));
  const facts = section(readme, '## Project facts', '\n## Contents');
  const factRows = tableRows(facts)[0].body.map((row) => ({ label: row[0].replace(/\*\*/g, ''), value: row[1] }));
  return {
    rows,
    suites: {
      forge: count(/(\d[\d,]*) Forge tests/),
      helper: count(/(\d[\d,]*) helper tests/),
      coreDemo: count(/(\d[\d,]*) core-demo regressions/),
      vaultDemo: count(/(\d[\d,]*) Vault-demo Python tests/),
    },
    mutations: { cases: Number(mutations[1].replace(/,/g, '')), categories: Number(mutations[2]) },
    testnetBoundaries: boundaries,
    evidenceParagraphs: paragraphs,
    facts: factRows,
  };
}

const HEADER = (source) =>
  `// GENERATED by frontend/scripts/sync-research.mjs from ${source}. Do not edit by hand; run \`npm run sync:data\`.\n`;

export function renderResearchModule(data) {
  return `${HEADER('README.md and docs/RESEARCH-LINK-CHECK.md')}import type { ResearchData } from './types';\n\nexport const RESEARCH: ResearchData = ${JSON.stringify(data, null, 2)};\n`;
}

export function renderStatusModule(data) {
  return `${HEADER('README.md (Project facts, Current status, Live testnet deployment, Evidence and replay)')}import type { StatusData } from './types';\n\nexport const STATUS: StatusData = ${JSON.stringify(data, null, 2)};\n`;
}

export function readDocuments(root = REPO_ROOT) {
  return {
    readme: readFileSync(join(root, 'README.md'), 'utf8'),
    linkCheck: readFileSync(join(root, 'docs', 'RESEARCH-LINK-CHECK.md'), 'utf8'),
  };
}

function main() {
  const { readme, linkCheck } = readDocuments();
  const outputs = [
    [RESEARCH_OUTPUT, renderResearchModule(buildResearch(readme, linkCheck))],
    [STATUS_OUTPUT, renderStatusModule(buildStatus(readme))],
  ];
  const check = process.argv.includes('--check');
  let stale = false;
  for (const [path, text] of outputs) {
    const current = existsSync(path) ? readFileSync(path, 'utf8') : '';
    if (current === text) continue;
    if (check) {
      console.error(`${relative(FRONTEND_ROOT, path)} is out of date with README.md / docs; run: npm run sync:data`);
      stale = true;
    } else writeFileSync(path, text);
  }
  if (stale) process.exit(1);
  console.log(check ? 'research and status modules match the documents' : 'synced src/data/research.ts and src/data/status.ts');
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main();
