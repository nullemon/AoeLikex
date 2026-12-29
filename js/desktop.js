// Only inside the Windows program (tools/desktop): there the page has window.DESKTOP. "Quit" in the main menu closes the program at once, for nothing is lost there; in the menus of a battle, and when
// somebody closes the window or presses Alt+F4 during one, it is asked first. The battle is saved before the question, so "Continue" brings it back.
import { front } from './pause.js';
const $ = (id) => document.getElementById(id), D = globalThis.DESKTOP;
export const quitBoard = D ? (board, boards, menu) => { menu.append(boards.sound); board('quit', 'Quit', () => D.quit()); } : () => {}; // the last row: Sound, Quit
export const full = D ? { can: true, on: () => D.full(), turn: () => D.turn(), heard: (f) => D.onFull(f) } : null;

export function desktop(app) {
  if (!D) return;
  const at = document.createElement('div'); at.id = 'menu-quit'; at.className = 'sheet closed'; at.hidden = true;
  at.innerHTML = '<h2>Quit Legends of India?</h2><p class="menu-note" role="status"></p><div class="stack"><button id="btn-quit-yes" class="primary" type="button">Quit</button><button id="btn-quit-back" class="plain" type="button">Back</button></div>';
  $('menu-saves').after(at);
  const running = () => !!app.game && !app.game.over && !app.hold;
  app.showQuit = (on) => {
    if (on) { const why = app.autosave(true), note = at.querySelector('.menu-note'); note.classList.toggle('bad', !!why); note.textContent = why ? 'This game could not be saved. If you quit now, it is lost.' : 'This game is saved. “Continue” in the main menu brings it back.'; }
    else if (at.hidden) return;
    at.hidden = !on; front(app, !on); if (on) $('btn-quit-back').focus({ focusVisible: false });
  };
  const ask = () => { if (!app.paused) app.togglePause(true); if (!app.paused) return D.quit(); for (const n of ['Sound', 'Keys', 'Saves']) app['show' + n](false); app.showQuit(true); };
  $('btn-quit-yes').addEventListener('click', () => D.quit()); $('btn-quit-back').addEventListener('click', () => app.showQuit(false));
  for (const stack of [$('btn-title').parentElement, $('menu-short').querySelector('.stack')]) { const b = document.createElement('button'); b.type = 'button'; b.className = 'plain'; b.textContent = 'Quit'; b.addEventListener('click', ask); stack.querySelector('.menu-leave').after(b); }
  D.onAsk(() => { if (!running()) return D.quit(); D.staying(); ask(); });
}
