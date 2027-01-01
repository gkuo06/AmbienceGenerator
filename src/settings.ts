import { options, type Tier, type SeatRate } from './engine/graphics';
import type { Quality } from './engine/renderer';

export function preferences(signal: AbortSignal, onChange: () => void, progressive = false) {
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const quality = document.querySelector<HTMLSelectElement>('#quality')!;
  const reduced = document.querySelector<HTMLInputElement>('#reduced-motion')!;
  const sensitivity = document.querySelector<HTMLInputElement>('#sensitivity')!;
  const cap = document.querySelector<HTMLSelectElement>('#limit')!;
  const rate = document.querySelector<HTMLSelectElement>('#rate')!;
  const key = progressive ? 'lhiver-runtime-v1' : 'lhiver-settings';
  if (progressive) {
    quality.replaceChildren(...['Automatic','Low','Balanced','High','Ultra'].map((label,i) =>
      new Option(label, i ? label.toLowerCase() : 'auto')));
    document.getElementById('seat-rate')!.hidden = false;
    document.getElementById('quality-help')!.textContent =
      'Automatic adjusts 3D resolution as you move. The seated frame rate applies only while resting.';
  }
  let override = false;
  const settings = { quality: 'balanced' as Quality, limit:'high' as Tier, rate:60 as SeatRate, reducedMotion: motion.matches, sensitivity: 1 };
  let saved;
  try {
    saved = JSON.parse(localStorage.getItem(key) ?? 'null');
    if (saved) {
      if (!progressive && ['balanced', 'battery', 'high'].includes(saved.quality)) settings.quality = saved.quality;
      if (typeof saved.reducedMotion === 'boolean') { settings.reducedMotion = saved.reducedMotion; override = true; }
      settings.sensitivity = Math.max(.4, Math.min(1.8, Number(saved.sensitivity) || 1));
    }
  } catch { /* Ignore obsolete preferences. */ }
  if (progressive) {
    Object.assign(settings,options(saved,new URLSearchParams(location.search)));
    cap.value = settings.limit;
    rate.value = String(settings.rate);
    cap.addEventListener('change', () => { settings.limit = cap.value as Tier; save(); }, { signal });
    rate.addEventListener('change', () => { settings.rate = Number(rate.value) as SeatRate; save(); }, { signal });
  }
  function capVisibility() { document.getElementById('automatic-limit')!.hidden = settings.quality !== 'auto'; }
  capVisibility();
  function save() {
    capVisibility();
    try { localStorage.setItem(key, JSON.stringify(settings)); } catch { /* Optional storage. */ }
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
