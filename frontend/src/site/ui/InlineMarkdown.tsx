import { Fragment, type ReactNode } from 'react';
import { hostedDocHref, repoFile } from '../config';

/** Resolves README-relative links. Published docs stay on this host; source files stay on GitHub. */
export function resolveDocLink(url: string): string {
  if (/^https?:\/\//.test(url)) return url;
  if (url.startsWith('/docs/')) return url;
  if (url.startsWith('#')) return hostedDocHref(`README.md${url}`) ?? `${repoFile('README.md')}${url}`;
  const hosted = hostedDocHref(url.replace(/^\.\.\//, ''));
  return hosted ?? repoFile(url.replace(/^\.\.\//, ''));
}

type Token = { kind: 'text' | 'code' | 'strong' | 'em'; value: string } | { kind: 'link'; label: string; url: string };

const PATTERN = /(\[((?:[^\]`]|`[^`]*`)+)\]\(([^)\s]+)\))|(`[^`]+`)|(\*\*[^*]+\*\*)|(\*[^*\s][^*]*\*)/g;

export function tokenize(source: string): Token[] {
  const tokens: Token[] = [];
  let last = 0;
  for (const match of source.matchAll(PATTERN)) {
    const index = match.index ?? 0;
    if (index > last) tokens.push({ kind: 'text', value: source.slice(last, index) });
    if (match[1]) tokens.push({ kind: 'link', label: match[2] ?? '', url: match[3] ?? '' });
    else if (match[4]) tokens.push({ kind: 'code', value: match[4].slice(1, -1) });
    else if (match[5]) tokens.push({ kind: 'strong', value: match[5].slice(2, -2) });
    else if (match[6]) tokens.push({ kind: 'em', value: match[6].slice(1, -1) });
    last = index + match[0].length;
  }
  if (last < source.length) tokens.push({ kind: 'text', value: source.slice(last) });
  return tokens;
}

function render(source: string, insideLink: boolean): ReactNode[] {
  return tokenize(source).map((token, index) => {
    switch (token.kind) {
      case 'text':
        return <Fragment key={index}>{token.value}</Fragment>;
      case 'code':
        return <code key={index}>{token.value}</code>;
      case 'strong':
        return <strong key={index}>{render(token.value, insideLink)}</strong>;
      case 'em':
        return <em key={index}>{render(token.value, insideLink)}</em>;
      case 'link':
        return insideLink ? <Fragment key={index}>{render(token.label, true)}</Fragment> : (
          <a key={index} href={resolveDocLink(token.url)} target="_blank" rel="noreferrer">{render(token.label, true)}</a>
        );
    }
  });
}

/** Renders the small inline Markdown subset used in README tables as React text; never as raw HTML. */
export function InlineMarkdown({ source }: { source: string }) {
  return <>{render(source, false)}</>;
}
