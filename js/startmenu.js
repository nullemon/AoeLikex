// The start screen with the picture of js/startview.js: carved boards on brass chains, and the set-up panel that opens beside them. ?plain in the address gives the older one.
//   app.title.ready()   everything is there and stands still, the boards do nothing yet; never fails, may be asked again
//   app.title.begin()   it moves, the boards can be used, the music may play; may be asked again
// The opening film (js/intro.js) calls these two when there is one; without it the screen begins by itself. The panel itself, #battles, .order and #help, is the one in index.html, not touched here.
import { StartView } from './startview.js';
import { stamped } from './fresh.js';
import { CAMPAIGNS, winsOf } from './campaigns.js';
const $ = (id) => document.getElementById(id), host = $('screen-start');

const sheet = new Promise((ok) => { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = stamped('css/start.css'); l.onload = l.onerror = ok; document.head.append(l); });
host.classList.add('view'); const view = new StartView(host), menu = document.createElement('nav'), shut = document.createElement('button');
menu.id = 'boards'; menu.setAttribute('aria-label', 'Main menu'); menu.inert = true;
shut.id = 'shut'; shut.type = 'button'; shut.className = 'arrow back'; shut.setAttribute('aria-label', 'Back to the menu'); host.append(menu, shut);

let from = null; // the board whose panel is open
const boards = {}, board = (key, name, press) => { const b = boards[key] = document.createElement('button'); b.type = 'button'; b.textContent = name; b.dataset.board = key; b.onclick = () => press(b); menu.append(b); return b; };
const show = (b, what) => { // the panel; what: which side of it
  if (from === b) return close();
  from?.setAttribute('aria-expanded', 'false'); from = b; b.setAttribute('aria-expanded', 'true'); host.classList.add('open'); $('help').hidden = what !== 'help'; $('help').scrollTop = 0;
  if (what === 'open') document.querySelector('[data-play=""]').click();
  if (what === 'legends') { // the first legend whose story is not yet told to its end
    if ($('battles').classList.contains('inside')) $('legend-head').firstChild?.click();
    const c = CAMPAIGNS.find((q) => winsOf(q) < q.chapters.length) || CAMPAIGNS[0]; document.querySelector(`[data-legend="${c.id}"]`)?.click();
  }
  (getComputedStyle(menu).display === 'none' ? shut : b).focus({ focusVisible: false });
};
function close() { if (!from) return; const b = from; from = null; b.setAttribute('aria-expanded', 'false'); host.classList.remove('open'); $('help').hidden = true; globalThis.app?.story?.untell?.(); b.focus({ focusVisible: false }); }

board('on', 'Continue', () => $('btn-continue').click());
board('open', 'Open Match', (b) => show(b, 'open')); board('legends', 'Campaigns', (b) => show(b, 'legends')); board('help', 'Controls', (b) => show(b, 'help'));
board('intro', 'Intro', () => { close(); title.ready().then(() => globalThis.app.intro.play()); }); board('credits', 'Credits', () => { close(); globalThis.app.credits.play(); });
for (const k of ['open', 'legends', 'help']) boards[k].setAttribute('aria-expanded', 'false');
shut.onclick = close; host.addEventListener('click', (e) => { if (e.target === host) close(); });
addEventListener('keydown', (e) => { if (e.key === 'Escape' && from && !host.hidden && $('screen-menu').hidden) close(); });
$('help-close').addEventListener('click', () => { if (from === boards.help) close(); });

const law = document.createElement('button'); law.type = 'button'; law.id = 'title-licences'; law.textContent = 'Licences'; host.append(law); // the page of js/licences.js, here laid over this screen
const lawful = (on) => { const at = $('screen-menu'); at.querySelector(':scope > .sheet').hidden = on; $('menu-licences').hidden = !on; at.hidden = !on; (on ? $('menu-licences').querySelector('.primary') : law).focus({ focusVisible: false }); };
law.onclick = () => { if ($('menu-licences')) lawful(true); };
const lawOpen = () => !globalThis.app?.game && $('menu-licences') && !$('menu-licences').hidden && !$('screen-menu').hidden;
$('screen-menu').addEventListener('click', (e) => { if (!globalThis.app?.game && e.target.closest('#menu-licences .primary')) lawful(false); }); addEventListener('keydown', (e) => { if (e.key === 'Escape' && lawOpen()) lawful(false); });
const hang = () => { // which boards hang there: only those that lead somewhere
  const b = $('btn-continue'), text = b.querySelector('small')?.textContent || (/^Continue: (.*) played$/.exec(b.textContent) || [])[1] || '', small = document.createElement('small'); small.textContent = text;
  boards.on.hidden = b.hidden || b.disabled; boards.on.replaceChildren('Continue', ...(text ? [small] : [])); boards.on.classList.toggle('two', !!text); boards.on.classList.toggle('long', text.length > 26);
  boards.intro.hidden = !globalThis.app?.intro; boards.credits.hidden = !globalThis.app?.credits; menu.dataset.count = Object.values(boards).filter((q) => !q.hidden).length; menu.toggleAttribute('data-few', boards.intro.hidden && boards.credits.hidden);
};
new MutationObserver(hang).observe($('btn-continue'), { attributes: true, childList: true, characterData: true, subtree: true }); hang();
new MutationObserver(() => { if (!host.hidden) { if (on) view.begin(); } else if (globalThis.app?.game) view.stop(); }).observe(host, { attributes: true, attributeFilter: ['hidden'] }); // a match has begun: the film is given back

let on = false, set = null;
export const title = {
  ready: () => set ||= Promise.all([sheet, view.ready(), document.fonts?.load("25px 'Bharat Title'").catch(() => {})]).then(() => { hang(); host.classList.add('there'); }),
  begin: () => title.ready().then(() => {
    const { app } = globalThis; on = true; menu.inert = false; hang(); view.begin(); if (app && !app.game && !app.music.want && app.audio.ctx?.state === 'running') app.music.play('title'); // before the first touch js/main.js waits for it
  }),
};
