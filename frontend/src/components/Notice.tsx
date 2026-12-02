import type { ReactNode } from 'react';
export function Notice({ children, tone = 'notice', title }: { children: ReactNode; tone?: 'notice' | 'danger'; title?: string }) {
  return <div className={`notice notice-${tone}`} role={tone === 'danger' ? 'alert' : 'note'}>
    {title ? <strong>{title}</strong> : null}<div>{children}</div>
  </div>;
}
