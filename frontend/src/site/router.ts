import { useEffect, useState } from 'react';

export type View = 'home' | 'live' | 'studio' | 'deployments' | 'research';

export interface Route {
  view: View;
  /** Landing section id for `#/how` style links, or the lane for `#/deployments/<lane>`. */
  param: string | null;
}

export const LANDING_SECTIONS = ['how', 'studio-story', 'testnets', 'live', 'evidence', 'research-teaser', 'architecture', 'boundaries'] as const;

/** Hosted builds open the wallet epoch when the visitor has not chosen a route. */
export function hostedEntryHash(hash: string, hosted: boolean): '#/live' | null {
  if (!hosted) return null;
  if (hash === '' || hash === '#' || hash === '#/') return '#/live';
  return null;
}

export function parseRoute(hash: string): Route {
  const path = hash.replace(/^#\/?/, '').split('?')[0] ?? '';
  const [head = '', tail = null] = path.split('/').filter(Boolean) as [string?, string?];
  if (head === 'live') return { view: 'live', param: tail === 'ethereum-sepolia' || tail === 'base-sepolia' || tail === 'unichain-sepolia' ? tail : null };
  if (head === 'studio') return { view: 'studio', param: null };
  if (head === 'deployments') return { view: 'deployments', param: tail ?? null };
  if (head === 'research') return { view: 'research', param: tail ?? null };
  if ((LANDING_SECTIONS as readonly string[]).includes(head)) return { view: 'home', param: head };
  return { view: 'home', param: null };
}

export const href = {
  home: () => '#/',
  section: (id: (typeof LANDING_SECTIONS)[number]) => `#/${id}`,
  live: (lane?: string) => (lane ? `#/live/${lane}` : '#/live'),
  studio: () => '#/studio',
  deployments: (lane?: string) => (lane ? `#/deployments/${lane}` : '#/deployments'),
  research: (group?: string) => (group ? `#/research/${group}` : '#/research'),
};

export function useHashRoute(): Route {
  const [route, setRoute] = useState<Route>(() => parseRoute(window.location.hash));
  useEffect(() => {
    const update = () => setRoute(parseRoute(window.location.hash));
    window.addEventListener('hashchange', update);
    return () => window.removeEventListener('hashchange', update);
  }, []);
  return route;
}
