import { useId } from 'react';
import { prefsChanged, resetPrefs, setPrefs, usePrefs, type Prefs } from '../lib/prefs';
import { canSpeak } from '../lib/speech';

/** A row of real radio inputs drawn as a segmented control: arrow keys and screen readers work for free. */
function Segmented<K extends keyof Prefs>({ name, label, value, options, hint }: { name: K; label: string; value: Prefs[K]; options: [Prefs[K], string][]; hint?: string }) {
  const id = useId();
  return (
    <fieldset>
      <legend className="mb-1.5 text-sm font-medium">{label}</legend>
      <div className="flex flex-wrap gap-1 rounded-lg border border-line p-1">
        {options.map(([v, l]) => (
          <label key={String(v)} className="min-w-0 flex-1">
            <input
              type="radio"
              name={`${id}-${String(name)}`}
              className="peer sr-only"
              checked={value === v}
              onChange={() => setPrefs({ [name]: v } as Partial<Prefs>)}
            />
            <span className="flex min-h-10 cursor-pointer items-center justify-center whitespace-nowrap rounded-md px-3 text-sm hover:bg-sunk peer-checked:bg-ink peer-checked:font-medium peer-checked:text-ground peer-checked:hover:bg-ink peer-focus-visible:outline-2 peer-focus-visible:outline-offset-1 peer-focus-visible:outline-[var(--focus)]">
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

const OVERLAYS: [Prefs['overlay'], string, string][] = [
  ['none', 'None', ''],
  ['cream', 'Cream', '#fff1c7'],
  ['yellow', 'Yellow', '#fff59e'],
  ['blue', 'Blue', '#cfe5ff'],
  ['green', 'Green', '#d3f2cf'],
  ['magenta', 'Pink', '#f7d3f0'],
  ['grey', 'Grey', '#dedede'],
];

function OverlayPicker({ value }: { value: Prefs['overlay'] }) {
  const id = useId();
  return (
    <fieldset>
      <legend className="mb-1.5 text-sm font-medium">Colour overlay</legend>
      <div className="flex flex-wrap gap-2">
        {OVERLAYS.map(([v, l, c]) => (
          <label key={v} className="cursor-pointer">
            <input type="radio" name={`${id}-overlay`} className="peer sr-only" checked={value === v} onChange={() => setPrefs({ overlay: v })} />
            <span className="flex min-h-10 items-center gap-2 rounded-lg border border-line px-3 text-sm peer-checked:border-ink peer-checked:font-medium peer-checked:ring-2 peer-checked:ring-ink peer-focus-visible:outline-2 peer-focus-visible:outline-offset-2 peer-focus-visible:outline-[var(--focus)]">
              <span aria-hidden="true" className="h-4 w-4 rounded-full border border-line" style={{ background: c || 'var(--surface)' }} />
              {l}
            </span>
          </label>
        ))}
      </div>
      <p className="mt-1 text-xs text-muted">Tints the whole screen, like a coloured reading sheet.</p>
    </fieldset>
  );
}

/**
 * Display and reading settings. The same panel opens from the site header,
 * the start screen and the exam's Settings button, and applies everywhere.
 */
export function DisplaySettings({ onDone }: { onDone?: () => void }) {
  const p = usePrefs();
  return (
    <div className="space-y-5">
      <Segmented name="text" label="Text size" value={p.text} options={[['normal', 'Standard'], ['large', 'Large'], ['xl', 'Larger'], ['xxl', 'Largest']]} hint="Scales everything, buttons included. Browser zoom works too." />
      <Segmented
        name="theme"
        label="Colours"
        value={p.theme}
        options={[['system', 'Device'], ['light', 'Light'], ['dark', 'Dark'], ['contrast', 'High contrast'], ['contrast-dark', 'Yellow on black']]}
      />
      <OverlayPicker value={p.overlay} />
      <Segmented
        name="font"
        label="Typeface"
        value={p.font}
        options={[['default', 'Standard'], ['sans', 'Sans serif'], ['hyperlegible', 'Atkinson Hyperlegible'], ['dyslexic', 'OpenDyslexic']]}
        hint="Atkinson Hyperlegible keeps similar letters apart. Some readers with dyslexia prefer OpenDyslexic."
      />
      <Segmented name="spacing" label="Line and letter spacing" value={p.spacing} options={[['normal', 'Standard'], ['wide', 'Wide']]} />
      <div className="space-y-3 border-t border-line pt-4">
        <Toggle
          label="Line focus"
          hint="Dims everything except a band that follows your pointer. With the keyboard, hold Alt and press the up or down arrow."
          checked={p.lineFocus}
          onChange={(v) => setPrefs({ lineFocus: v })}
        />
        {p.lineFocus && <Segmented name="lineFocusSize" label="Band height" value={p.lineFocusSize} options={[['sm', 'One line'], ['md', 'Three lines'], ['lg', 'Five lines']]} />}
        {canSpeak() && (
          <Toggle label="Read aloud" hint="Adds a button that reads each question and its choices with your device's voices." checked={p.readAloud} onChange={(v) => setPrefs({ readAloud: v })} />
        )}
        <Toggle label="Reduce motion" hint="Turns off movement in the interface. Your device's own setting is always respected." checked={p.motion === 'reduce'} onChange={(v) => setPrefs({ motion: v ? 'reduce' : 'system' })} />
      </div>
      <div className="flex items-center justify-between gap-3 border-t border-line pt-4">
        <button type="button" className="min-h-10 text-sm text-muted underline underline-offset-2 hover:text-ink disabled:opacity-40" disabled={prefsChanged(p) === 0} onClick={resetPrefs}>
          Reset to standard
        </button>
        {onDone && (
          <button type="button" onClick={onDone} className="inline-flex h-10 items-center rounded-lg border border-line bg-surface px-4 text-sm font-medium hover:bg-sunk active:scale-[0.98]">
            Done
          </button>
        )}
      </div>
    </div>
  );
}
