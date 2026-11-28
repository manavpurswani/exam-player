import { useEffect, useState } from 'react';

/** Hash routing so the static build works from any path, offline, with no server config. */
export function useRoute(): string[] {
  const read = () => {
    const h = window.location.hash.replace(/^#\/?/, '');
    const path = h.split('?')[0];
    return path ? path.split('/').map(decodeURIComponent) : [];
  };
  const [route, setRoute] = useState(read);
  useEffect(() => {
    const on = () => {
      setRoute(read());
      window.scrollTo({ top: 0, behavior: 'instant' as ScrollBehavior });
    };
    window.addEventListener('hashchange', on);
    return () => window.removeEventListener('hashchange', on);
  }, []);
  return route;
}

export function href(...parts: string[]): string {
  return '#/' + parts.map(encodeURIComponent).join('/');
}

export function go(...parts: string[]) {
  window.location.hash = href(...parts).slice(1);
}

export function query(): URLSearchParams {
  const h = window.location.hash;
  const i = h.indexOf('?');
  return new URLSearchParams(i >= 0 ? h.slice(i + 1) : '');
}
