// The start screen with the picture of js/startview.js: carved boards on brass chains, and the set-up panel that opens beside them. ?plain in the address gives the older one.
//   app.title.ready()   everything is there and stands still, the boards do nothing yet; never fails, may be asked again
//   app.title.begin()   it moves, the boards can be used, the music may play; may be asked again
// The opening film (js/intro.js) calls these two when there is one; without it the screen begins by itself. The panel itself, #battles, .order and #help, is the one in index.html, not touched here.
import { StartView } from './startview.js';
import { stamped } from './fresh.js';
import { CAMPAIGNS, winsOf, find, following, won } from './campaigns.js';
const $ = (id) => document.getElementById(id), host = $('screen-start');

const sheet = new Promise((ok) => { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = stamped('css/start.css'); l.onload = l.onerror = ok; document.head.append(l); });
host.classList.add('view'); const view = new StartView(host), menu = document.createElement('nav'), shut = document.createElement('button');
menu.id = 'boards'; menu.setAttribute('aria-label', 'Main menu'); menu.inert = true;
shut.id = 'shut'; shut.type = 'button'; shut.className = 'arrow back'; shut.setAttribute('aria-label', 'Back to the menu'); host.append(menu, shut);

let from = null; // the board whose panel is open
const boards = {}, board = (key, name, press) => { const b = boards[key] = document.createElement('button'); b.type = 'button'; b.textContent = name; b.dataset.board = key; b.onclick = () => press(b); menu.append(b); return b; };
const show = (b, what) => { // the panel; what: which side of it
  if (from === b) return close();
  from?.setAttribute('aria-expanded', 'false'); from = b; b.setAttribute('aria-expanded', 'true'); host.classList.add('open'); $('help').hidden = what !== 'help'; if (what === 'help') globalThis.app?.how?.show('first');
  if (what === 'open') document.querySelector('[data-play=""]').click();
  if (what === 'legends') { // the first legend whose story is not yet told to its end
    if ($('battles').classList.contains('inside')) $('legend-head').firstChild?.click();
    const c = CAMPAIGNS.find((q) => winsOf(q) < q.chapters.length) || CAMPAIGNS[0]; document.querySelector(`[data-legend="${c.id}"]`)?.click();
  }
  (getComputedStyle(menu).display === 'none' ? shut : b).focus({ focusVisible: false });
};
function close() { if (!from) return; const b = from; from = null; b.setAttribute('aria-expanded', 'false'); host.classList.remove('open'); $('help').hidden = true; globalThis.app?.story?.untell?.(); b.focus({ focusVisible: false }); }

let mapped = null; // the map of the campaigns (js/campmap.js), fetched when it is first wanted; on a phone, or when it cannot be had, the list serves
const map = () => (mapped ||= Promise.all([import('./campmap.js'), new Promise((ok, no) => { const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = stamped('css/campmap.css'); l.onload = ok; l.onerror = no; document.head.append(l); })]).then(([m]) => m.campaignMap(host, { onClose: () => boards.legends.focus({ focusVisible: false }) })).catch((e) => { mapped = null; throw e; }));

board('on', 'Continue', () => $('btn-continue').click());
board('open', 'Single Player', (b) => show(b, 'open')); board('legends', 'Campaigns', (b) => (matchMedia('(min-width: 901px) and (min-height: 521px)').matches ? map().then((m) => { close(); m.open(); }, () => show(b, 'legends')) : show(b, 'legends')));
board('load', 'Load Game', () => { const { app } = globalThis; close(); app.audio.start(); app.showSaves(true); }); // the list of kept games, js/ui.js
board('maker', 'Build a Map', (b) => { close(); b.disabled = true; title.ready().then(() => import('./mapmaker.js')).then((m) => m.openMaker(globalThis.app)).catch((e) => console.error('map builder', e)).finally(() => { b.disabled = false; }); }); // js/mapmaker.js, only read when it is opened
board('help', 'How to Play', (b) => show(b, 'help')); board('sound', 'Sound', () => sounds(true));
// what is seen of the great piece on a wide screen (css/start.css, tools/pack_menu.py): the shields hang behind their name boards, each a layer of its own that swings a little
for (const k of ['open', 'legends']) { const name = document.createElement('span'), [shade, shield] = ['shade', 'shield'].map((q) => { const i = document.createElement('i'); i.className = q; return i; }); name.textContent = boards[k].textContent; boards[k].replaceChildren(shade, shield, name); }
board('intro', 'Intro', () => { close(); title.ready().then(() => globalThis.app.intro.play()); }); board('credits', 'Credits', () => { close(); globalThis.app.credits.play(); });
for (const k of ['open', 'legends', 'help']) boards[k].setAttribute('aria-expanded', 'false');
shut.onclick = close; host.addEventListener('click', (e) => { if (e.target === host) close(); });
addEventListener('keydown', (e) => { if (e.key === 'Escape' && from && !host.hidden && $('screen-menu').hidden) close(); });
$('help-close').addEventListener('click', () => { if (from === boards.help) close(); });

const law = document.createElement('button'); law.type = 'button'; law.id = 'title-licences'; law.textContent = 'Licences'; host.append(law); // the page of js/licences.js, here laid over this screen
const lawful = (on) => { const at = $('screen-menu'); at.querySelector(':scope > .sheet').hidden = on; $('menu-licences').hidden = !on; at.hidden = !on; (on ? $('menu-licences').querySelector('.primary') : law).focus({ focusVisible: false }); };
law.onclick = () => { if ($('menu-licences')) lawful(true); };
// the page of the four volumes, laid over this screen in the same way
function sounds(on) { const { app } = globalThis; close(); if (on) app.audio.start(); app.showSound(on); $('screen-menu').hidden = !on; (on ? $('btn-sound-back') : boards.sound).focus({ focusVisible: false }); }
const soundOpen = () => !globalThis.app?.game && !$('menu-sound').hidden && !$('screen-menu').hidden;
$('btn-sound-back').addEventListener('click', () => { if (!globalThis.app?.game) sounds(false); }); addEventListener('keydown', (e) => { if (e.key === 'Escape' && soundOpen()) sounds(false); });
const lawOpen = () => !globalThis.app?.game && $('menu-licences') && !$('menu-licences').hidden && !$('screen-menu').hidden;
$('screen-menu').addEventListener('click', (e) => { if (!globalThis.app?.game && e.target.closest('#menu-licences .primary')) lawful(false); }); addEventListener('keydown', (e) => { if (e.key === 'Escape' && lawOpen()) lawful(false); });
const hang = () => { // which boards hang there: only those that lead somewhere
  const b = $('btn-continue'), text = b.querySelector('small')?.textContent || (/^Continue: (.*) played$/.exec(b.textContent) || [])[1] || '', small = document.createElement('small'); small.textContent = text;
  boards.on.hidden = b.hidden || b.disabled; boards.on.replaceChildren('Continue', ...(text ? [small] : [])); boards.on.title = text; boards.on.classList.toggle('two', !!text); boards.on.classList.toggle('long', text.length > 26);
  boards.load.hidden = b.hidden || b.disabled; boards.intro.hidden = !globalThis.app?.intro; boards.credits.hidden = !globalThis.app?.credits; menu.dataset.count = Object.values(boards).filter((q) => !q.hidden && q !== boards.load && q !== boards.sound).length; menu.toggleAttribute('data-few', boards.intro.hidden && boards.credits.hidden);
};
new MutationObserver(hang).observe($('btn-continue'), { attributes: true, childList: true, characterData: true, subtree: true }); hang();
new MutationObserver(() => { if (!host.hidden) { if (on) view.begin(); } else if (globalThis.app?.game) view.stop(); }).observe(host, { attributes: true, attributeFilter: ['hidden'] }); // a match has begun: the film is given back

let on = false, set = null, came = false;
export const title = {
  ready: () => set ||= Promise.all([sheet, view.ready(), document.fonts?.load("25px 'Bharat Title'").catch(() => {})]).then(() => { hang(); host.classList.add('there'); }),
  begin: () => title.ready().then(() => {
    const { app } = globalThis; on = true; menu.inert = false; hang(); view.begin(); if (app && !app.game && !app.music.want && app.audio.ctx?.state === 'running') app.music.play('title'); // before the first touch js/main.js waits for it
    if (app && !app.game && app.play && !came && matchMedia('(min-width: 901px) and (min-height: 521px)').matches) { const { campaign } = find(app.play), id = (won(app.play) && following(app.play)?.id) || app.play; map().then((m) => (won(app.play) && winsOf(campaign) === campaign.chapters.length ? m.open() : m.open(campaign, id))).catch(() => {}); } came = true; // back from a battle: the map, where the next one appears; after the last one all the legends
  }),
};
