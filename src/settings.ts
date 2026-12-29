import type { Quality } from './engine/renderer';

export function preferences(signal: AbortSignal, onChange: () => void) {
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const quality = document.querySelector<HTMLSelectElement>('#quality')!;
  const reduced = document.querySelector<HTMLInputElement>('#reduced-motion')!;
  const sensitivity = document.querySelector<HTMLInputElement>('#sensitivity')!;
  let override = false;
  const settings = { quality: 'balanced' as Quality, reducedMotion: motion.matches, sensitivity: 1 };
  try {
    const saved = JSON.parse(localStorage.getItem('lhiver-settings') ?? 'null');
    if (saved) {
      if (['balanced', 'battery', 'high'].includes(saved.quality)) settings.quality = saved.quality;
      if (typeof saved.reducedMotion === 'boolean') { settings.reducedMotion = saved.reducedMotion; override = true; }
      settings.sensitivity = Math.max(.4, Math.min(1.8, Number(saved.sensitivity) || 1));
    }
  } catch { /* Ignore obsolete preferences. */ }
  function save() {
    try { localStorage.setItem('lhiver-settings', JSON.stringify(settings)); } catch { /* Optional storage. */ }
    onChange();
  }
  quality.value = settings.quality;
  reduced.checked = settings.reducedMotion;
  sensitivity.value = String(settings.sensitivity);
  quality.addEventListener('change', () => { settings.quality = quality.value as Quality; save(); }, { signal });
  reduced.addEventListener('change', () => { override = true; settings.reducedMotion = reduced.checked; save(); }, { signal });
  sensitivity.addEventListener('input', () => { settings.sensitivity = Number(sensitivity.value); save(); }, { signal });
  motion.addEventListener('change', event => {
    if (!override) { reduced.checked = settings.reducedMotion = event.matches; onChange(); }
  }, { signal });
  return settings;
}
