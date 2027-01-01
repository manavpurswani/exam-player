import { motion } from 'framer-motion';
import { useState, type ButtonHTMLAttributes, type ReactNode, type Ref } from 'react';
import { prefsChanged, usePrefs } from '../lib/prefs';
import { Dialog } from './Dialog';
import { DisplaySettings } from './DisplaySettings';
import { href } from '../lib/router';
import { useT } from '../lib/i18n';

type Variant = 'primary' | 'secondary' | 'ghost' | 'danger';

const variants: Record<Variant, string> = {
  primary: 'bg-accent text-accent-ink hover:brightness-110 border border-transparent',
  secondary: 'bg-surface text-ink border border-line hover:bg-sunk',
  ghost: 'bg-transparent text-ink border border-transparent hover:bg-sunk',
  danger: 'bg-surface text-bad border border-line hover:bg-sunk',
};

export function Button({
  variant = 'secondary',
  size = 'md',
  className = '',
  children,
  ...rest
}: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: Variant; size?: 'sm' | 'md' | 'lg'; ref?: Ref<HTMLButtonElement> }) {
  const sz = size === 'sm' ? 'h-8 px-3 text-sm pointer-coarse:h-11' : size === 'lg' ? 'h-12 px-6 text-base' : 'h-10 px-4 text-sm pointer-coarse:h-11';
  return (
    <button
      type="button"
      className={`inline-flex items-center justify-center gap-2 rounded-lg font-medium transition-[filter,background-color] duration-100 active:scale-[0.98] disabled:opacity-45 disabled:pointer-events-none select-none ${sz} ${variants[variant]} ${className}`}
      {...rest}
    >
      {children}
    </button>
  );
}

export function LinkButton({ to, variant = 'secondary', size = 'md', className = '', children }: { to: string; variant?: Variant; size?: 'sm' | 'md' | 'lg'; className?: string; children: ReactNode }) {
  const sz = size === 'sm' ? 'h-8 px-3 text-sm pointer-coarse:h-11' : size === 'lg' ? 'h-12 px-6 text-base' : 'h-10 px-4 text-sm pointer-coarse:h-11';
  return (
    <a href={to} className={`inline-flex items-center justify-center gap-2 rounded-lg font-medium transition-[filter,background-color] duration-100 active:scale-[0.98] select-none ${sz} ${variants[variant]} ${className}`}>
      {children}
    </a>
  );
}

export function Card({ children, className = '' }: { children: ReactNode; className?: string }) {
  return <div className={`rounded-2xl border border-line bg-surface ${className}`}>{children}</div>;
}

export function Chip({ children, tone = 'muted', className = '' }: { children: ReactNode; tone?: 'accent' | 'flag' | 'good' | 'bad' | 'muted'; className?: string }) {
  return <span className={`inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-xs font-medium tint-${tone} ${className}`}>{children}</span>;
}

export function Field({ label, hint, children }: { label: string; hint?: string; children: ReactNode }) {
  return (
    <label className="block">
      <span className="mb-1.5 block text-sm font-medium">{label}</span>
      {children}
      {hint && <span className="mt-1 block text-xs text-muted">{hint}</span>}
    </label>
  );
}

export const inputCls =
  'w-full rounded-lg border border-line bg-surface px-3 h-10 pointer-coarse:h-11 text-[15px] text-ink placeholder:text-muted/70 focus:outline-2 focus:outline-[var(--focus)] focus:outline-offset-1';

export const textareaCls =
  'w-full rounded-lg border border-line bg-surface px-3 py-2 text-[15px] text-ink placeholder:text-muted/70 focus:outline-2 focus:outline-[var(--focus)] focus:outline-offset-1';

export function Skeleton({ className = '' }: { className?: string }) {
  return <div className={`animate-pulse rounded-lg bg-sunk ${className}`} />;
}

export function Logo({ className = '' }: { className?: string }) {
  return (
    <a href={href()} className={`inline-flex min-h-10 pointer-coarse:min-h-11 items-center gap-2 font-display text-[17px] font-semibold tracking-tight ${className}`}>
      <svg width="22" height="22" viewBox="0 0 32 32" aria-hidden="true">
        <rect x="3" y="3" width="26" height="26" rx="7" fill="var(--accent)" />
        <path d="M10 11h12M10 16h12M10 21h7" stroke="var(--accent-ink)" strokeWidth="2.6" strokeLinecap="round" />
      </svg>
      Exam Player
    </a>
  );
}

/** Opens display and reading settings from any page. */
export function DisplayButton({ className = '' }: { className?: string }) {
  const [open, setOpen] = useState(false);
  const p = usePrefs();
  const n = prefsChanged(p);
  const t = useT();
  return (
    <>
      <button type="button" onClick={() => setOpen(true)} className={`inline-flex min-h-10 pointer-coarse:min-h-11 items-center gap-1.5 rounded-md px-3 text-muted hover:bg-sunk hover:text-ink ${className}`} aria-haspopup="dialog">
        <svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"><path d="M3 16 8.5 4h1L15 16M5.3 11.5h6.4" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" /><path d="M14.5 9.5c1.6 0 2.5.8 2.5 2.3V16m0-2.7c-.4 1.7-1.5 2.9-3 2.9-1.2 0-2-.7-2-1.7 0-1.3 1.3-1.9 5-1.9" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" /></svg>
        <span className="max-sm:sr-only">{t('ds_display')}</span>{n ? <span className="num rounded bg-sunk px-1 text-[11px] text-ink">{n}</span> : null}
      </button>
      <Dialog open={open} onClose={() => setOpen(false)} title={t('displayTitle')} wide>
        <DisplaySettings onDone={() => setOpen(false)} />
      </Dialog>
    </>
  );
}

const NAV: [string, string][] = [
  ['library', 'Library'],
  ['history', 'My exams'],
  ['teach', 'Teach'],
];

export function SiteHeader({ right }: { right?: ReactNode }) {
  const [menu, setMenu] = useState(false);
  const link = 'flex min-h-10 pointer-coarse:min-h-11 items-center rounded-md px-3 text-muted hover:bg-sunk hover:text-ink';
  return (
    <header className="no-print border-b border-line bg-surface/80 backdrop-blur supports-[backdrop-filter]:bg-surface/70 sticky top-0 z-30">
      <div className="mx-auto flex h-14 max-w-6xl items-center justify-between gap-2 px-4">
        <Logo className="shrink-0" />
        <nav aria-label="Main" className="flex items-center gap-0.5 text-sm">
          <div className="hidden items-center gap-0.5 sm:flex">
            {NAV.map(([to, label]) => <a key={to} className={link} href={href(to)}>{label}</a>)}
          </div>
          <a className={`${link} sm:hidden`} href={href('library')}>Library</a>
          <DisplayButton />
          <div className="relative sm:hidden">
            <button type="button" className={link} aria-expanded={menu} aria-controls="site-menu" onClick={() => setMenu(!menu)}>
              <span className="sr-only">Menu</span>
              <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M3.5 6h13M3.5 10h13M3.5 14h13" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" /></svg>
            </button>
            {menu && (
              <div id="site-menu" className="absolute right-0 top-12 w-44 rounded-xl border border-line bg-surface p-1.5 shadow-[var(--shadow)]">
                {NAV.slice(1).map(([to, label]) => <a key={to} className={`${link} w-full`} href={href(to)} onClick={() => setMenu(false)}>{label}</a>)}
              </div>
            )}
          </div>
          {right}
        </nav>
      </div>
    </header>
  );
}

export function SiteFooter() {
  return (
    <footer className="no-print mt-24 border-t border-line">
      <div className="mx-auto flex max-w-6xl flex-col gap-6 px-4 py-10 text-sm text-muted md:flex-row md:justify-between">
        <div className="max-w-md space-y-2">
          <Logo className="text-ink" />
          <p>
            Free and open source. Not affiliated with College Board, ACT, the IB, Cambridge or any exam board, and it ships no past papers. It is
            not proctoring software. Exam and curriculum names are trademarks of their owners, used only to say what a pack practises.
          </p>
        </div>
        <div className="grid grid-cols-2 gap-x-10 gap-y-2 pointer-coarse:gap-y-0">
          <a className="hover:text-ink pointer-coarse:inline-flex pointer-coarse:min-h-11 pointer-coarse:items-center" href={href('library')}>Library</a>
          <a className="hover:text-ink pointer-coarse:inline-flex pointer-coarse:min-h-11 pointer-coarse:items-center" href={href('teach')}>For teachers</a>
          <a className="hover:text-ink pointer-coarse:inline-flex pointer-coarse:min-h-11 pointer-coarse:items-center" href={href('data')}>Your data</a>
          <a className="hover:text-ink pointer-coarse:inline-flex pointer-coarse:min-h-11 pointer-coarse:items-center" href="https://github.com/manavpurswani/exam-player">Source code</a>
          <a className="hover:text-ink pointer-coarse:inline-flex pointer-coarse:min-h-11 pointer-coarse:items-center" href={href('privacy')}>Privacy</a>
          <a className="hover:text-ink pointer-coarse:inline-flex pointer-coarse:min-h-11 pointer-coarse:items-center" href={href('terms')}>Terms</a>
        </div>
      </div>
    </footer>
  );
}

export function Page({ children, wide = false }: { children: ReactNode; wide?: boolean }) {
  return (
    <div className="min-h-full flex flex-col">
      <a href="#main" onClick={(e) => { e.preventDefault(); document.getElementById('main')?.focus(); }} className="sr-only-focusable fixed left-3 top-3 z-[60] rounded-lg bg-ink px-4 py-2 text-sm font-medium text-ground">Skip to content</a>
      <SiteHeader />
      <motion.main
        id="main"
        tabIndex={-1}
        initial={{ y: 8 }}
        animate={{ y: 0 }}
        transition={{ duration: 0.2, ease: 'easeOut' }}
        className={`mx-auto w-full flex-1 px-4 pt-10 focus:outline-none ${wide ? 'max-w-6xl' : 'max-w-4xl'}`}
      >
        {children}
      </motion.main>
      <SiteFooter />
    </div>
  );
}

export function Empty({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <div className="rounded-2xl border border-dashed border-line px-6 py-12 text-center">
      <p className="font-medium">{title}</p>
      {children && <div className="mt-2 text-sm text-muted">{children}</div>}
    </div>
  );
}

export function fmtDuration(ms: number): string {
  const s = Math.max(0, Math.round(ms / 1000));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const sec = s % 60;
  if (h) return `${h}:${String(m).padStart(2, '0')}:${String(sec).padStart(2, '0')}`;
  return `${m}:${String(sec).padStart(2, '0')}`;
}

export function fmtShort(ms: number): string {
  const s = Math.round(ms / 1000);
  if (s < 60) return `${s}s`;
  const m = Math.floor(s / 60);
  return s % 60 ? `${m}m ${s % 60}s` : `${m}m`;
}
