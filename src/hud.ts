import type { Mode } from './engine/scheduler';
import type { Seat } from './world/config';

export const element = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T;

export function createHud(seats: Seat[], signal: AbortSignal) {
  const prompt = element('sit-prompt');
  const floorLabel = element('floor-label');
  const guide = element('seat-guide');
  element('seat-count').textContent = `${seats.length} QUIET SPOTS`;
  guide.replaceChildren();
  for (const seat of seats) {
    const item = document.createElement('li');
    const marker = document.createElement('span');
    const details = document.createElement('div');
    const name = document.createElement('h3');
    const directions = document.createElement('p');
    marker.textContent = seat.id;
    name.textContent = seat.name;
    directions.textContent = seat.directions;
    details.append(name, directions);
    item.append(marker, details);
    guide.append(item);
  }

  let noticeTimeout: ReturnType<typeof setTimeout>;
  signal.addEventListener('abort', () => clearTimeout(noticeTimeout));
  return {
    notice(text: string) {
      clearTimeout(noticeTimeout);
      const notice = element('notice');
      notice.textContent = text;
      notice.hidden = false;
      noticeTimeout = setTimeout(() => { notice.hidden = true; }, 6500);
    },
    show(mode: Mode, currentSeat: Seat | null, nearby: Seat | null) {
      document.body.dataset.mode = mode;
      element('welcome').hidden = mode !== 'welcome';
      element('resume').hidden = mode !== 'paused';
      element('seat-bar').hidden = mode !== 'seated';
      element('crosshair').hidden = mode !== 'walking';
      prompt.hidden = !nearby || mode !== 'walking';
      for (const hud of document.querySelectorAll<HTMLElement>('.hud')) {
        hud.classList.toggle('concealed', mode === 'seated' || mode === 'transition');
      }
      if (currentSeat) element('seat-name').textContent = currentSeat.name;
    },
    proximity(seat: Seat | null, floor: string) {
      if (prompt.hidden !== !seat) prompt.hidden = !seat;
      if (seat && element('prompt-title').textContent !== seat.prompt) element('prompt-title').textContent = seat.prompt;
      if (floorLabel.textContent !== floor) floorLabel.textContent = floor;
    },
    dialogs(onOpen: () => void) {
      for (const name of ['guide', 'settings']) {
        const dialog = element<HTMLDialogElement>(`${name}-dialog`);
        element(`${name}-open`).addEventListener('click', () => { onOpen(); dialog.showModal(); }, { signal });
        dialog.querySelectorAll('button').forEach(button => button.addEventListener('click', () => dialog.close(), { signal }));
        dialog.addEventListener('click', event => {
          if (event.target !== dialog) return;
          const r = dialog.getBoundingClientRect();
          if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) dialog.close();
        }, { signal });
      }
    },
  };
}
