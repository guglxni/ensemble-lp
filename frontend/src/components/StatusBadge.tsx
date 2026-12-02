import type { ReactNode } from 'react';

type Tone = 'signal' | 'notice' | 'danger' | 'muted';
export function StatusBadge({ children, tone = 'muted' }: { children: ReactNode; tone?: Tone }) {
  return <span className={`status-badge status-${tone}`}><span aria-hidden="true" className="status-dot" />{children}</span>;
}
