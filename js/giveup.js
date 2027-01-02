// Asked before a leader is given up with the Delete button or key: a page of the game, not a line in the corner, for a battle can hang on it. Nobody with a name dies: badly wounded, and carried away.
import { front } from './pause.js';
import { housed, mortal } from './missions/kit.js';
const $ = (id) => document.getElementById(id);
let page = null, close = null;
function make() {
  page = document.createElement('div'); page.id = 'menu-giveup'; page.className = 'sheet closed'; page.hidden = true;
  page.innerHTML = '<h2></h2><p class="menu-note"></p><div class="stack"><button id="btn-giveup-no" class="primary" type="button">No, go on fighting</button><button id="btn-giveup-yes" class="plain" type="button">Yes</button></div>';
  $('menu-saves').after(page); $('btn-giveup-no').addEventListener('click', () => close?.(false)); $('btn-giveup-yes').addEventListener('click', () => close?.(true));
}
// What is lost with him, true to the rules of this battle.
export function price(g, u) {
  const ruler = g.ruler(u) || (!g.mission && u.def.hero && (g.homes?.() === false)); if (!ruler) return `Badly wounded, ${u.def.name} leaves the field and does not come back in this battle.`;
  return !g.task?.village || mortal(g) || !housed(g) ? 'With this leader the battle is lost at once.' : 'Badly wounded, your leader leaves the field and does not come back. If your ' + (g.mission.village?.hall === 'camp' ? 'camp' : 'Royal Hall') + ' falls after that, the battle is lost.';
}
export function giveUp(app, lords) {
  if (!page) make(); const g = app.game, was = app.paused, u = lords.find((e) => g.ruler(e)) || lords[0], names = lords.map((e) => e.def.name), all = names.length > 1 ? names.slice(0, -1).join(', ') + ' and ' + names.at(-1) : names[0];
  if (!was) app.togglePause(true); if (!app.paused) return;
  page.querySelector('h2').textContent = `Give up ${all}?`; page.querySelector('p').textContent = 'Do you really want this? ' + price(g, u);
  close = (yes) => {
    close = null; page.hidden = true; front(app, true); if (!was) app.togglePause(false); if (!yes || app.game !== g || g.over) return;
    for (const e of lords) if (!e.dead) g.kill(e); app.view.selected.clear(); app.ui.dirty = true;
  };
  page.hidden = false; front(app, false); $('btn-giveup-no').focus({ focusVisible: false });
}
// The menu was closed another way, with Escape or P: that is a no.
export function forget() { close = null; if (page) page.hidden = true; }
