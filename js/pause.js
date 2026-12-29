// Enter halts the game and opens a small panel; Enter again goes on. P, Escape and the button Menu open the long menu as before.
// The panel lies in #screen-menu beside the long menu and uses its pages (saved games, sound, controls); "Back" there leads to whichever of the two was open.
// #menu-line is the place where a line can be typed one day. Nothing is there now, and nothing is shown.
const $ = (id) => document.getElementById(id), AGAIN = 'gives up this game';

// Tab stays on the sheet that lies over everything: it never wanders to the buttons behind it.
addEventListener('keydown', (e) => {
  if (e.key !== 'Tab' || e.ctrlKey || e.metaKey || e.altKey) return;
  const top = ['#mapmaker .dim', '#screen-menu', '#screen-end'].map((q) => document.querySelector(q)).find((x) => x && !x.hidden && x.checkVisibility()); if (!top) return;
  const all = [...top.querySelectorAll('button, input, select, [tabindex]')].filter((x) => !x.disabled && x.tabIndex >= 0 && x.checkVisibility({ visibilityProperty: true })); if (!all.length) return;
  const at = all.indexOf(document.activeElement); e.preventDefault(); e.stopImmediatePropagation();
  all[at < 0 ? (e.shiftKey ? all.length - 1 : 0) : (at + (e.shiftKey ? -1 : 1) + all.length) % all.length].focus();
}, true);

export function pausePanel(app) {
  const all = [['Go on', () => app.togglePause()], ['Save', () => app.showSaves(true)], ['Sound', () => $('btn-volume').click()], ['Your kingdom', () => app.showAll(true)], ['How to Play', () => app.showKeys(true)], ['Start again', () => $('btn-restart').click()], ['Save and leave', () => $('btn-title').click()]];
  const at = document.createElement('div'); at.id = 'menu-short'; at.className = 'sheet closed'; at.hidden = true;
  at.innerHTML = `<h2 class="title">${document.querySelector('#screen-menu .title').innerHTML}</h2><p class="menu-note" role="status"></p><div id="menu-line" hidden></div><div class="stack"></div>`;
  at.querySelector('.stack').append(...all.map(([name, act], n) => { const b = document.createElement('button'); b.type = 'button'; b.className = n ? 'plain' : 'primary'; b.textContent = name; if (name === 'Start again') b.append(Object.assign(document.createElement('small'), { textContent: AGAIN })); if (name === 'Save and leave') b.classList.add('menu-leave'); b.addEventListener('click', act); return b; }));
  $('screen-menu').firstElementChild.after(at);
}
// The first leaf of the menu, the long or the short one, is shown (true) or gives way to another page.
export function front(app, on) { $('screen-menu').querySelector('.sheet').hidden = !on || !!app.short; const s = $('menu-short'); if (s) s.hidden = !on || !app.short; }
// Is this Enter meant for the game? Not while something is typed or a story is told, not on the pages before and after a match, and not when a button of an open page has been chosen with the keys.
export function enter(app, e) {
  if (e.key !== 'Enter' || e.repeat || e.isComposing || e.ctrlKey || e.metaKey || e.altKey || !app.game || app.game.over || app.hold || app.story.on) return false;
  if (e.target.closest('input, textarea, select, [contenteditable]') || e.target.closest('.screen:not([hidden]) button')) return false;
  if ([...document.querySelectorAll('.screen:not([hidden])')].some((s) => s.id !== 'screen-menu')) return false;
  e.preventDefault(); app.togglePause(true); document.activeElement?.blur(); return true;
}
