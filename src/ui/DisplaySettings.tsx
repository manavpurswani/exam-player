import { useId } from 'react';
import { prefsChanged, resetPrefs, setPrefs, usePrefs, type Prefs } from '../lib/prefs';
import { canSpeak } from '../lib/speech';
import { useT, type T } from '../lib/i18n';

/** A row of real radio inputs drawn as a segmented control: arrow keys and screen readers work for free. */
function Segmented<K extends keyof Prefs>({ name, label, value, options, hint }: { name: K; label: string; value: Prefs[K]; options: [Prefs[K], string][]; hint?: string }) {
  const id = useId();
  return (
    <fieldset>
      <legend className="mb-1.5 text-sm font-medium">{label}</legend>
      <div className="flex flex-wrap gap-1 rounded-lg border border-line p-1">
        {options.map(([v, l]) => (
          <label key={String(v)} className="grow">
            <input
              type="radio"
              name={`${id}-${String(name)}`}
              className="peer sr-only"
              checked={value === v}
              onChange={() => setPrefs({ [name]: v } as Partial<Prefs>)}
            />
            <span className="flex min-h-11 cursor-pointer items-center justify-center whitespace-nowrap rounded-md px-3 text-sm hover:bg-sunk peer-checked:bg-ink peer-checked:font-medium peer-checked:text-ground peer-checked:hover:bg-ink peer-focus-visible:outline-2 peer-focus-visible:outline-offset-1 peer-focus-visible:outline-[var(--focus)]">
              {l}
            </span>
          </label>
        ))}
      </div>
      {hint && <p className="mt-1 text-xs text-muted">{hint}</p>}
    </fieldset>
  );
}

function Toggle({ label, hint, checked, onChange }: { label: string; hint?: string; checked: boolean; onChange: (v: boolean) => void }) {
  return (
    <label className="flex cursor-pointer items-start gap-3">
      <input type="checkbox" className="peer sr-only" role="switch" checked={checked} onChange={(e) => onChange(e.target.checked)} />
      <span
        aria-hidden="true"
        className="relative mt-0.5 h-6 w-10 shrink-0 rounded-full border border-line bg-sunk transition-colors duration-100 peer-checked:border-accent peer-checked:bg-accent peer-focus-visible:outline-2 peer-focus-visible:outline-offset-2 peer-focus-visible:outline-[var(--focus)] peer-checked:[&>span]:translate-x-4"
      >
        <span className="absolute left-0.5 top-0.5 h-[18px] w-[18px] rounded-full bg-surface shadow transition-transform duration-150 ease-out" />
      </span>
      <span>
        <span className="block text-sm font-medium">{label}</span>
        {hint && <span className="block text-xs text-muted">{hint}</span>}
      </span>
    </label>
  );
}

const OVERLAYS = [
  ['none', 'ds_none', ''],
  ['cream', 'ds_cream', '#fff1c7'],
  ['yellow', 'ds_yellow', '#fff59e'],
  ['blue', 'ds_blue', '#cfe5ff'],
  ['green', 'ds_green', '#d3f2cf'],
  ['magenta', 'ds_pink', '#f7d3f0'],
  ['grey', 'ds_grey', '#dedede'],
] as const satisfies readonly (readonly [Prefs['overlay'], string, string])[];

function OverlayPicker({ value, t }: { value: Prefs['overlay']; t: T }) {
  const id = useId();
  return (
    <fieldset>
      <legend className="mb-1.5 text-sm font-medium">{t('ds_overlay')}</legend>
      <div className="flex flex-wrap gap-2">
        {OVERLAYS.map(([v, l, c]) => (
          <label key={v} className="cursor-pointer">
            <input type="radio" name={`${id}-overlay`} className="peer sr-only" checked={value === v} onChange={() => setPrefs({ overlay: v })} />
            <span className="flex min-h-11 items-center gap-2 rounded-lg border border-line px-3 text-sm peer-checked:border-ink peer-checked:font-medium peer-checked:ring-2 peer-checked:ring-ink peer-focus-visible:outline-2 peer-focus-visible:outline-offset-2 peer-focus-visible:outline-[var(--focus)]">
              <span aria-hidden="true" className="h-4 w-4 rounded-full border border-line" style={{ background: c || 'var(--surface)' }} />
              {t(l)}
            </span>
          </label>
        ))}
      </div>
      <p className="mt-1 text-xs text-muted">{t('ds_overlayHint')}</p>
    </fieldset>
  );
}

/**
 * Display and reading settings. The same panel opens from the site header,
 * the start screen and the exam's Settings button, and applies everywhere.
 */
export function DisplaySettings({ onDone }: { onDone?: () => void }) {
  const p = usePrefs();
  const t = useT();
  return (
    <div className="space-y-5">
      <Segmented name="text" label={t('ds_textSize')} value={p.text} options={[['normal', t('ds_standard')], ['large', t('ds_large')], ['xl', t('ds_larger')], ['xxl', t('ds_largest')]]} hint={t('ds_textHint')} />
      <Segmented
        name="theme"
        label={t('ds_colours')}
        value={p.theme}
        options={[['system', t('ds_device')], ['light', t('ds_light')], ['dark', t('ds_dark')], ['contrast', t('ds_highContrast')], ['contrast-dark', t('ds_yellowOnBlack')]]}
      />
      <OverlayPicker value={p.overlay} t={t} />
      <Segmented
        name="font"
        label={t('ds_typeface')}
        value={p.font}
        options={[['default', t('ds_standard')], ['sans', t('ds_sans')], ['hyperlegible', 'Atkinson Hyperlegible'], ['dyslexic', 'OpenDyslexic']]}
        hint={t('ds_fontHint')}
      />
      <Segmented name="spacing" label={t('ds_spacing')} value={p.spacing} options={[['normal', t('ds_standard')], ['wide', t('ds_wide')]]} />
      <div className="space-y-3 border-t border-line pt-4">
        <Toggle
          label={t('ds_lineFocus')}
          hint={t('ds_lineFocusHint')}
          checked={p.lineFocus}
          onChange={(v) => setPrefs({ lineFocus: v })}
        />
        {p.lineFocus && <Segmented name="lineFocusSize" label={t('ds_band')} value={p.lineFocusSize} options={[['sm', t('ds_oneLine')], ['md', t('ds_threeLines')], ['lg', t('ds_fiveLines')]]} />}
        {canSpeak() && (
          <Toggle label={t('ds_readAloud')} hint={t('ds_readAloudHint')} checked={p.readAloud} onChange={(v) => setPrefs({ readAloud: v })} />
        )}
        <Toggle label={t('ds_reduceMotion')} hint={t('ds_reduceMotionHint')} checked={p.motion === 'reduce'} onChange={(v) => setPrefs({ motion: v ? 'reduce' : 'system' })} />
      </div>
      <div className="flex items-center justify-between gap-3 border-t border-line pt-4">
        <button type="button" className="min-h-11 text-sm text-muted underline underline-offset-2 hover:text-ink disabled:opacity-40" disabled={prefsChanged(p) === 0} onClick={resetPrefs}>
          {t('ds_reset')}
        </button>
        {onDone && (
          <button type="button" onClick={onDone} className="inline-flex h-11 items-center rounded-lg border border-line bg-surface px-4 text-sm font-medium hover:bg-sunk active:scale-[0.98]">
            {t('ds_done')}
          </button>
        )}
      </div>
    </div>
  );
}
