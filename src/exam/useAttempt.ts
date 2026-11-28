import { useCallback, useEffect, useRef, useState } from 'react';
import { reduceAttempt, type AttemptAction } from '../pack/attempt';
import type { Attempt } from '../pack/types';
import { getAttempt, saveAttempt } from '../store/db';

/** A gap longer than this between clock ticks (lid closed, device asleep) is an interruption, not exam time. */
const GAP_MS = 60_000;

export type SaveState = 'saved' | 'saving' | 'failed';

/**
 * Loads an attempt, runs its clock and saves every change to this device.
 * Saving never needs the network, so a dropped connection changes nothing.
 * Closing the tab pauses the clock; reopening resumes where the student was.
 */
export function useAttempt(id: string) {
  const [attempt, setAttempt] = useState<Attempt | null | undefined>(undefined);
  const [save, setSave] = useState<SaveState>('saved');
  const [lastSaved, setLastSaved] = useState<number | null>(null);
  const ref = useRef<Attempt | null>(null);
  ref.current = attempt ?? null;

  const dispatch = useCallback((action: AttemptAction) => {
    setAttempt((prev) => (prev ? reduceAttempt(prev, action) : prev));
  }, []);

  // Load, and log the resume if this attempt was interrupted before.
  useEffect(() => {
    let alive = true;
    getAttempt(id).then((a) => {
      if (!alive) return;
      if (a && a.status === 'in-progress' && a.log.length > 3) setAttempt(reduceAttempt(a, { type: 'resume' }));
      else setAttempt(a ?? null);
    });
    return () => {
      alive = false;
    };
  }, [id]);

  // The clock. Wall-clock deltas, so a throttled background tab still keeps time.
  const running = attempt?.status === 'in-progress';
  useEffect(() => {
    if (!running) return;
    let last = Date.now();
    const timer = window.setInterval(() => {
      const now = Date.now();
      const delta = now - last;
      last = now;
      if (delta > GAP_MS) {
        dispatch({ type: 'pause' });
        dispatch({ type: 'resume' });
        return;
      }
      dispatch({ type: 'tick', ms: delta });
    }, 1000);
    return () => window.clearInterval(timer);
  }, [running, dispatch]);

  // Autosave: quickly after a change, at most every 2 s during plain clock ticks.
  const pending = useRef<number | null>(null);
  const lastWrite = useRef(0);
  const prevLogLen = useRef(0);
  useEffect(() => {
    if (!attempt) return;
    const meaningful = attempt.log.length !== prevLogLen.current || attempt.status !== 'in-progress';
    prevLogLen.current = attempt.log.length;
    const wait = meaningful ? 150 : Math.max(0, 2000 - (Date.now() - lastWrite.current));
    if (pending.current) window.clearTimeout(pending.current);
    // Clock ticks save quietly; only real changes show "Saving…".
    if (meaningful) setSave('saving');
    pending.current = window.setTimeout(() => {
      const a = ref.current;
      if (!a) return;
      lastWrite.current = Date.now();
      saveAttempt(a).then(
        () => {
          setSave('saved');
          setLastSaved(Date.now());
        },
        () => setSave('failed'),
      );
    }, wait);
  }, [attempt]);

  // Closing or hiding the page: record the pause and write immediately.
  useEffect(() => {
    const onHide = () => {
      const a = ref.current;
      if (!a || a.status !== 'in-progress') return;
      const paused = reduceAttempt(a, { type: 'pause' });
      saveAttempt(paused);
    };
    window.addEventListener('pagehide', onHide);
    return () => window.removeEventListener('pagehide', onHide);
  }, []);

  return { attempt, dispatch, save, lastSaved, setAttempt };
}

export function useOnline() {
  const [online, setOnline] = useState(typeof navigator === 'undefined' ? true : navigator.onLine);
  useEffect(() => {
    const on = () => setOnline(true);
    const off = () => setOnline(false);
    window.addEventListener('online', on);
    window.addEventListener('offline', off);
    return () => {
      window.removeEventListener('online', on);
      window.removeEventListener('offline', off);
    };
  }, []);
  return online;
}
