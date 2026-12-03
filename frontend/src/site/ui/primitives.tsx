import { useEffect, useRef, useState, type ReactNode } from 'react';
import { shortHex } from '../../lib/format';

/** The EnsembleLP five-bin mark (assets/brand/ensemblelp-logo.svg), redrawn inline so it inherits no external request. */
export function BinMark({ size = 28, title }: { size?: number; title?: string }) {
  return <svg className="bin-mark" width={size} height={size} viewBox="0 0 512 512" role={title ? 'img' : undefined} aria-hidden={title ? undefined : true} aria-label={title}>
    <rect x="8" y="8" width="496" height="496" rx="112" fill="#0d1110" stroke="#2c3934" strokeWidth="16" />
    <rect x="94" y="218" width="48" height="112" rx="18" fill="#c2b2ff" />
    <rect x="162" y="174" width="48" height="156" rx="18" fill="#79d9e7" />
    <rect x="230" y="102" width="52" height="228" rx="19" fill="#c8f36a" />
    <rect x="302" y="174" width="48" height="156" rx="18" fill="#79d9e7" />
    <rect x="370" y="218" width="48" height="112" rx="18" fill="#c2b2ff" />
    <path d="M86 366H426" stroke="#718078" strokeWidth="12" strokeLinecap="round" />
    <circle cx="256" cy="366" r="14" fill="#edf3eb" />
  </svg>;
}

export function ExternalLink({ href, children, className }: { href: string; children: ReactNode; className?: string }) {
  return <a className={className} href={href} target="_blank" rel="noreferrer">{children}{' '}<span className="sr-only">(opens in a new tab)</span></a>;
}

/** Explorer link for an address or transaction; the full value stays available to screen readers and copy. */
export function ExplorerLink({ explorer, kind, value, full = false, label }: { explorer: string; kind: 'address' | 'tx'; value: string; full?: boolean; label?: string }) {
  return <a className="explorer-link mono-value" href={`${explorer}/${kind}/${value}`} target="_blank" rel="noreferrer" title={value}>
    <span aria-hidden={full ? undefined : true}>{full ? value : shortHex(value, 6, 4)}</span>
    {' '}<span className="sr-only">{full ? 'on block explorer (opens in a new tab)' : `${label ?? (kind === 'tx' ? 'Transaction' : 'Address')} ${value} on block explorer (opens in a new tab)`}</span>
  </a>;
}

type CopyState = 'idle' | 'copied' | 'failed';

export function CopyButton({ value, label }: { value: string; label: string }) {
  const [state, setState] = useState<CopyState>('idle');
  const timer = useRef<number | undefined>(undefined);
  useEffect(() => () => window.clearTimeout(timer.current), []);
  const copy = async () => {
    try {
      if (!navigator.clipboard) throw new Error('Clipboard unavailable');
      await navigator.clipboard.writeText(value);
      setState('copied');
    } catch {
      setState('failed');
    }
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => setState('idle'), 2400);
  };
  return <button type="button" className="copy-button" onClick={() => { void copy(); }} aria-label={`Copy ${label}`}>
    <span aria-hidden="true">{state === 'copied' ? 'Copied' : state === 'failed' ? 'Copy failed' : 'Copy'}</span>
    <span className="sr-only" aria-live="polite">{state === 'copied' ? `${label} copied` : state === 'failed' ? `Could not copy ${label}; select the text instead` : ''}</span>
  </button>;
}

type ChipTone = 'signal' | 'notice' | 'danger' | 'neutral' | 'alice' | 'bob';

/** Status chip: words plus a shape, never colour alone. */
export function Chip({ tone = 'neutral', children, shape }: { tone?: ChipTone; children: ReactNode; shape?: 'dot' | 'square' | 'diamond' | 'ring' }) {
  const mark = shape ?? (tone === 'signal' ? 'dot' : tone === 'notice' ? 'diamond' : tone === 'danger' ? 'square' : 'ring');
  return <span className={`chip chip-${tone}`}><span className={`chip-mark chip-mark-${mark}`} aria-hidden="true" />{children}</span>;
}

export function SectionHead({ id, eyebrow, title, lead, children }: { id: string; eyebrow: string; title: ReactNode; lead?: ReactNode; children?: ReactNode }) {
  return <header className="section-head">
    <p className="eyebrow">{eyebrow}</p>
    <h2 id={id} tabIndex={-1}>{title}</h2>
    {lead ? <p className="lead">{lead}</p> : null}
    {children}
  </header>;
}

export function HashValue({ value, label }: { value: string; label: string }) {
  return <span className="hash-value"><code className="mono-value" title={value}>{shortHex(value, 8, 6)}</code><span className="sr-only">{value}</span><CopyButton value={value} label={label} /></span>;
}
