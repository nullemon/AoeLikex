// The HTML interface around the map: resources, selection panel, command buttons, messages.
import { given, shown as keyFor, keyed, tapped, onKeys } from './keys.js';
import { slow, read } from './access.js';
import { kindOf, royalTent } from './sprites.js';
import { firstLine } from './missions/first_line.js';
import { roam, roams } from './scout.js';
import { stamped, pic as kept } from './fresh.js';
import { LOOK } from './looks.js';
import { LOT, priceOf, feeOf } from './market.js';
import { UNITS, BUILDINGS, BUILD_MENU, RES, RES_LABEL, resWord, PLAYERS, AGES, AGE_MAX, POP_CAP, queued, nameOf, ageOf, armorOf, faceOf, reachOf, volleyOf } from './data.js';
import { IMPROVEMENTS, costNow, offers, range } from './improve.js';
import { STUDIES, ROWS, MOST, stateOf, running, begin, drop, timeOf, slits, plate } from './vidya.js';
import { barred, taken } from './kingdoms.js';
import { NAMES as TREE_NAMES } from './grove.js';
import { PLACES, SLOTS, AUTOS, look, store, forget, fetchSlot, outdated } from './save.js';
import { LEVEL_NAME } from './levels.js';
import { find } from './campaigns.js';
import { LINES } from './regions.js';
import { FORMS, formOf } from './orders.js';
import { navigable } from './dock.js';
import { Works } from './works.js';
import { shown, shut, letterOf, byLetter } from './places.js'; import { sign } from './highground.js';

const $ = (id) => document.getElementById(id);
const costText = (cost) => Object.entries(cost).map(([k, v]) => v + ' ' + resWord(k)).join(', ');
// Names on buttons have room for one line.
const BRIEF = { 'Fishing Boat': 'Fishing', 'Chola Spearman': 'Chola', Swordsman: 'Swords', 'Javelin Thrower': 'Javelins', 'Matchlock Man': 'Matchlock', Storehouse: 'Stores', 'Archer Tower': 'Archers', Watchtower: 'Watch', 'Royal Guard': 'Guard', 'Elephant Yard': 'Elephants', 'Archery Yard': 'Archery', 'Siege Yard': 'Siege', 'Weapon Smithy': 'Smithy', 'House of Healing': 'Healing', 'Bamboo Fence': 'Fence', 'Bamboo Gate': 'Small gate', 'Malik-e-Maidan': 'Malik', Mahashilakantaka: 'Mahashila', 'Maratha Light Horse': 'Maratha', 'Afghan Rider': 'Afghan', 'Elephant Archers': 'Bow Eleph.', 'Rajput Horseman': 'Rajput', 'Prithviraj Chauhan': 'Prithviraj', 'Govind Rai of Delhi': 'Govind Rai', 'Shiva Kashid': 'Shiva Kashid', 'Shivaji Maharaj': 'Shivaji Maharaj', 'Bhil Archer': 'Bhil', 'Gond Archer': 'Gond', 'Dandpatta Swordsman': 'Dandpatta', 'Cart from Jinji': 'Cart', 'Load from Jalna': 'Loads', 'Load from Surat': 'Loads' }; // who sits in a litter keeps the whole name; two kinds of archers or swordsmen side by side are told apart
const LETTERS = 'ertyuiofgjklzcvbnm'; // not W A S D, Q, X, H and P, which have work of their own
// The villager's menu on a computer: the buildings lie in three trays, each with its name on a tab beside them. Only one tray is open, so that there are few pictures to look through. A fourth tab, for a mixed crowd, holds the orders of its soldiers.
const SORTS = [['town', 'Town', 'house', 'Houses, fields, the mill, stores, the market and the house of learning.'], ['army', 'Soldiers', 'barracks', 'The houses where soldiers are trained and their weapons made.'], ['guard', 'Defence', 'tower', 'Watchtowers, towers, the fort, walls and gates.'], ['orders', 'Orders', '', 'The orders for the soldiers among those chosen.']];
const TRAY = { barracks: 'army', range: 'army', stable: 'army', elephantpen: 'army', siegeyard: 'army', smithy: 'army', lookout: 'guard', tower: 'guard', fort: 'guard', malik: 'guard', fence: 'guard', fence_gate_x: 'guard', wall: 'guard', gate_x: 'guard' }, trayOf = (t) => TRAY[t] || 'town';
const EMPTY = '<i class="cmd" style="visibility:hidden" aria-hidden="true"></i>'; // a place in the bar that is kept free
const ADVICE = 'age-of-india-advice', GOALS = 'age-of-india-goals', small = () => innerHeight < 520 || innerWidth < 560; // small: a phone
const NOBLE = new Map(Object.values(UNITS).filter((u) => u.hero).map((u) => [u.name, u.short || u.name])), brief = (name) => NOBLE.get(name) || BRIEF[name] || (name.length > 10 ? name.split(' ').pop() : name); // a hero keeps the whole name, or the short form given in data.js: never the last word alone
const needs = (what) => (/ Age$/.test(what) ? `Needs the <u>${what}</u>` : what.replace(/(this battle)$/, '<u>$1</u>')); // why a button is dark; the name of the age stays on one line
// What a button does, in one sentence: what is missing or needed stays, and the first sentence that says what it is. The whole text is in its label for those who listen.
const brisk = (text) => { const l = text.replace(/ Press( again)?: .*$/, '').split(/(?<=[.!?])\s+(?=[A-Z])/); let said = 0; return l.filter((t, n) => (n === 0 && /\(/.test(t)) || /^(Missing|Needs|Not |You have|With Shift)/.test(t) || !said++).join(' '); };
const costTag = (cost, have) => `<em class="cost">${Object.entries(cost).map(([k, v]) => `<i class="${k}${have[k] < v ? ' short' : ''}">${v}</i>`).join('')}</em>`;
const clock = (t) => { t = Math.max(0, Math.ceil(t)); return Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0'); };
// Why no more people come, in one plain sentence: houses are missing, or the age holds no more.
export function roomText(g) {
  const p = g.players[0], most = g.popMostOf(0), age = AGES[p.age].name;
  if (p.popCap < most) return `No room for more people. Build houses.`;
  if (g.mission) return `You have ${p.popCap} people, as many as there can be.`;
  if (p.age < g.lastAge) return `The ${age} can hold ${most} people. The next age holds more.`;
  if (most < POP_CAP && !g.rules) return `The ${age} can hold ${most} people. The Great Capital at the Royal Hall holds ${POP_CAP}.`;
  return `Your kingdom holds ${most} people, as many as there can be.`;
}
// The weapon a kind of soldier is known by, shown large on its button (pictures: tools/blender/arms.py). Villagers, carriers and carts have none.
const ARMS = { spearman: 'spear', javelin: 'spear', phalangite: 'spear', cholaguard: 'spear', kadambavasa: 'spear', matchlockman: 'gun', camelgun: 'gun', owncamelgun: 'gun', figueiredo: 'gun', trumpeter: '', rathamusala: '', ram: '', caravan: '' };
// The weapon of a kind of soldier. A king or lord has none: he is known by the umbrella over his button.
export const armOf = (t) => { const d = UNITS[t]; if (!d || d.unarmed || d.hero || d.heals) return ''; if (t in ARMS) return ARMS[t]; const far = d.range > 1.5; return { inf: 'sword', archer: 'bow', cav: far ? 'bow' : 'lance', chariot: 'bow', elephant: far ? 'bow' : 'goad', gun: 'cannon' }[d.cls] || ''; };
const armTag = (t) => { const a = armOf(t); return a ? `<i class="arm" style="background-image:url(${stamped(`assets/ui/w_${a}.png`)})"></i>` : ''; };
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

// The stone of an age, fetched before it is needed.
const STONE = 'ring sunk tablet face tile tile_h tile_p tile_on tile_x qtile qtile_h qtile_p qtile_on chip chip_h chip_p plate plate_h plate_p prime prime_h prime_p zin zin_h zin_p zout zout_h zout_p joint lintelp lintel cornice wall pil arch mapbay march plaque gate'.split(' ');
const fetched = {};
function quarry(age) {
  for (const a in fetched) if (a < age - 1) fetched[a] = []; // what the page still shows, the page keeps
  if (fetched[age] || !(age <= AGE_MAX)) return;
  const small = matchMedia('(max-width: 560px), (max-height: 520px)').matches;
  const plain = devicePixelRatio <= 1; // an ordinary screen has its own cut of the great carvings, see image-set in game.css
  fetched[age] = STONE.filter((k) => !small || !/^(z|qtile|arch|plaque)/.test(k)).map((k) => { const i = new Image(), [n, state] = k.split('_'); i.src = stamped(`assets/ui/${n}${small && /^(mapbay|lintelp?|cornice|joint|ring)$/.test(n) ? 's' : ''}${age}${state ? '_' + state : ''}${plain && /^(march|lintelp?|cornice|pil|arch|mapbay|joint)$/.test(n) ? '_1x' : ''}.webp`); return i; });
}

const royal = (t) => (UNITS[t]?.hero ? ' royal' + (/\S{13}/.test(UNITS[t].name) ? ' lengthy' : '') : ''); // the button of a leader; lengthy: a name with a word that needs its letters closer together (css/leader.css)
export class UI {
  constructor(app) {
    this.app = app;
    this.dirty = true;
    this.sig = '';
    this.t = 0;
    this.news = [];
    this.el = { info: $('info'), cmds: $('cmds'), hint: $('hint'), toasts: $('toasts'), clock: $('clock'), pop: $('pop') };
    // The board of the Vidyapitha (js/vidya.js): rows of studies by subject. It opens over the panel while that building is selected.
    const st = this.el.studies = document.createElement('div'); st.id = 'studies'; st.hidden = true; st.innerHTML = '<div class="lore"><h4></h4><div class="count">Studies running <b></b></div><div class="bar"><i></i></div><p class="says"></p></div><div class="board"></div>'; $('hud').append(st);
    st.addEventListener('click', (e) => { const b = e.target.closest('button[data-act]'); if (b) this.act(b.dataset.act, b.dataset.arg); });
    st.addEventListener('pointerover', (e) => { const b = e.target.closest('button[data-arg]'); if (b) this.sayStudy(b.dataset.arg); });
    st.addEventListener('focusin', (e) => { const b = e.target.closest('button[data-arg]'); if (b) this.sayStudy(b.dataset.arg); });
    st.addEventListener('pointerdown', () => { this.held = true; });
    for (const ev of ['pointerdown', 'wheel', 'contextmenu']) st.addEventListener(ev, (e) => e.stopPropagation()); // the land below is not clicked through it; the release goes on to the window, which lets the board be drawn anew
    this.resEl = {};
    for (const r of RES) this.resEl[r] = $('res-' + r);
    this.el.cmds.addEventListener('click', (e) => {
      const b = e.target.closest('button[data-act]');
      if (b) this.act(b.dataset.act, b.dataset.arg);
    });
    for (const el of [this.el.cmds, this.el.info]) el.addEventListener('pointerdown', () => { this.held = true; }); // a button under a finger is not exchanged for a new one, or the press would be lost
    for (const ev of ['pointerup', 'pointercancel', 'blur']) window.addEventListener(ev, () => { if (this.held) setTimeout(() => { this.held = false; this.dirty = true; }, 0); });
    const showHint = (e) => {
      const b = e.target.closest('button[data-hint]');
      if (!b) return;
      const touch = matchMedia('(hover: none)').matches, menu = this.lettered, letter = touch ? '' : menu ? (b.dataset.act === 'build' && letterOf(b.dataset.arg)) : LETTERS[[...this.el.cmds.querySelectorAll('[data-act="build"], [data-act="train"]')].indexOf(b)];
      this.tell(touch ? b.dataset.hint : brisk(b.dataset.hint), b.querySelector('.cost'), touch ? 5000 : 0, b.dataset.name);
      const key = letter || (touch ? '' : b.dataset.key) || '';
      if (key) { const s = document.createElement('small'); s.textContent = `Key ${keyFor(key).toUpperCase()}`; this.el.hint.append(' ', s); }
      const h = this.el.hint, half = h.offsetWidth / 2 + 6, at = b.getBoundingClientRect(), z = app.scale || 1; // over the button it speaks of; the bar may be enlarged (app.fit in js/main.js)
      h.style.left = Math.max(half + (this.el.toasts.children.length && innerWidth > 900 ? this.el.toasts.offsetWidth + 14 : 0), Math.min(innerWidth / z - half, (at.left + at.width / 2) / z)) + 'px';
    };
    for (const el of [this.el.cmds, this.el.info]) { el.addEventListener('pointerover', showHint); el.addEventListener('focusin', showHint); }
    this.el.cmds.addEventListener('wheel', (e) => { this.el.cmds.scrollLeft += e.deltaY; }, { passive: true });
    const quiet = () => this.tell(app.view.placing ? this.defaultHint : ''); // while a building is placed the advice stays
    for (const el of [this.el.cmds, this.el.info]) { el.addEventListener('pointerout', quiet); el.addEventListener('focusout', quiet); }
    this.passOn(this.el.toasts); this.passOn($('tasks')); this.works = new Works(this);
    $('tasks').addEventListener('click', (e) => { const b = e.target.closest('[data-do]'), g = app.game; if (b) { if (g && !app.paused && !g.over && (!app.view.placing || (g.mission.lesson && (b.dataset.do === 'where' || !app.input.stopPlacing()))) && (!g.mission.sure || g.mission.sure(g, b.dataset.do))) g.mission.act(g, b.dataset.do); this.dirty = true; return; } if (e.target.closest('.fold')) this.foldGoals(); else if (this.brief) this.foldGoals(false); else return; }); // only the small arrow folds the goals; a touch anywhere opens them again
    $('tasks').addEventListener('pointerover', (e) => { if (e.pointerType === 'mouse' && e.target.closest('.asks > b, #tasks > b, .fold')) this.over = true; }); $('tasks').addEventListener('pointerleave', () => { this.over = false; });
    $('tasks').addEventListener('keydown', (e) => { if ((e.key === 'Enter' || e.key === ' ') && e.target.closest('.fold')) { e.preventDefault(); e.stopPropagation(); this.foldGoals(); } });
    $('btn-news').addEventListener('click', () => this.showNews($('news').hidden));
    $('news').addEventListener('click', (e) => { const r = e.target.closest('[data-n]'), m = r && this.news[+r.dataset.n]; if (m && m.at) { this.showNews(false); this.show(m.at); } });
    this.el.info.addEventListener('click', (e) => {
      const b = e.target.closest('[data-act]');
      if (b) this.act(b.dataset.act, b.dataset.arg);
    });
    $('goods').addEventListener('click', (e) => { const r = e.target.closest('.res'); if (r) this.tell(r.title, null, 4000); });
    // On a computer the four shortcuts stand in the bar at the top, out of the way of everything; on a small screen they stay below, under the thumb.
    const wide = matchMedia('(min-width: 901px) and (min-height: 521px)'), seat = () => { if (wide.matches) $('goods').after($('quick')); else $('info').after($('quick')); }; seat(); wide.addEventListener('change', seat);
    $('btn-idle').addEventListener('click', (e) => app.nextIdle(e.shiftKey));
    // A second press soon after the first, while the same soldiers are still the chosen ones: the view goes to them. In a host too large for one choice it takes the next part instead (selectArmy).
    $('btn-army').addEventListener('click', () => { const ids = () => app.input.selectedEnts().map((e) => e.id).join(), now = performance.now(), was = ids(), again = was && now - (app.armyAt || -9e9) < 3000 && was === app.armyIds; app.selectArmy(); app.armyAt = now; app.armyIds = ids(); if (again && was === app.armyIds) app.goTo(app.input.selectedEnts()); });
    $('btn-army').addEventListener('dblclick', () => app.goTo(app.input.selectedEnts())); // twice: to where they are
    // Only a second press directly after the first means "the others": whoever has done anything else in between begins again.
    const other = (army, idle) => { if (!army) app.round = null; if (!idle) app.idleAt = null; };
    addEventListener('pointerdown', (e) => { const on = (q) => !!(e.target.closest && e.target.closest(q)); other(on('#btn-army'), on('#btn-idle')); }, true);
    addEventListener('keydown', (e) => { if (e.key === 'Shift') return; const k = given(e); other(k === ',', k === '.'); }, true);
    const quick = ['btn-idle', 'btn-army', 'btn-home'].map((id) => [$(id), $(id).title]), titles = () => { for (const [b, t] of quick) b.title = keyed(t); this.dirty = true; }; onKeys(titles); titles();
    $('btn-box').addEventListener('click', () => { app.view.boxMode = !app.view.boxMode; this.dirty = true; });
    $('btn-home').addEventListener('click', () => app.goHome(true));
    $('btn-in').addEventListener('click', () => app.renderer.zoomStep(1));
    $('btn-out').addEventListener('click', () => app.renderer.zoomStep(-1));
    $('btn-menu').addEventListener('click', () => app.togglePause());
  }

  // The slip above the panel. What a button does stays while the pointer is on it; advice goes away by itself.
  tell(text, cost = null, stay = 0, label = '') { // label: the name of an order, written before what it does
    const h = this.el.hint, [, name, rest] = /^([^(.:]+)\(.*?\)\. ?(.*)$/.exec(cost ? text : '') || [, '', text];
    clearTimeout(this.quiet); h.style.left = '';
    h.textContent = rest;
    if (name) { const b = document.createElement('b'); b.textContent = name; h.prepend(b, cost.cloneNode(true)); }
    else if (label) { const b = document.createElement('b'), full = (/^[A-Z][^:.,]{0,20}(?=:)/.exec(text) || [text.startsWith(label) ? label : ''])[0]; b.textContent = full || label; h.textContent = full ? text.slice(full.length) : ' ' + text; h.prepend(b); } // the button has room for a short name only: here the full one
    if (stay) this.quiet = setTimeout(() => { h.textContent = ''; }, stay);
  }
  // A new age is a great day: its name is hung up over the town for a moment.
  herald(age) {
    const h = $('herald'), img = h.querySelector('img');
    img.src = stamped(`assets/ui/t_age${age}.png`); img.alt = AGES[age].name; img.hidden = false; img.onerror = () => { img.hidden = true; };
    h.querySelector('p').textContent = 'Age ' + AGES[age].roman; h.hidden = false;
    clearTimeout(this.proclaimed); this.proclaimed = setTimeout(() => { h.hidden = true; }, 5500);
  }
  // What is lacking, in numbers.
  // The words over a button that is dark for its price: what is missing comes first.
  short(cost, says) { const l = this.lack(cost, ''); return l ? `Missing:${l.slice(6, -5)}. ${says}` : says; }
  openTray(type) { if (type && trayOf(type) !== this.sort && this.el.cmds.querySelector('.sorts')) { this.sort = trayOf(type); this.dirty = true; } }
  // Advice is given the first two times only (kept in this browser): whoever knows the game does not need it.
  fresh(text, placing) {
    if (!text) return false; const key = placing ? 'placing' : text.slice(0, 18); if (!this.known) try { this.known = JSON.parse(localStorage.getItem(ADVICE)) || {}; } catch (e) { this.known = {}; }
    if (this.known[key] >= 2) return false; this.known[key] = (this.known[key] || 0) + 1; try { localStorage.setItem(ADVICE, JSON.stringify(this.known)); } catch (e) { /* storage unavailable */ } return true;
  }
  givesBack(all) { const sum = {}; for (const b of all) for (const [k, v] of Object.entries(this.app.game.unbuilt(b))) sum[k] = (sum[k] || 0) + v; const l = Object.entries(sum).map(([k, v]) => `${v} ${resWord(k)}`); return `Stop building${all.length > 1 ? ` all ${all.length}` : ''}? ${l.length ? `${l.length > 1 ? l.slice(0, -1).join(', ') + ' and ' + l.at(-1) : l[0]} ${l.length > 1 || Object.values(sum)[0] > 1 ? 'come' : 'comes'} back.` : 'Nothing comes back.'} Press again.`; }
  lack(cost, what) {
    const have = this.app.game.players[0].res, short = Object.entries(cost || {}).filter(([k, v]) => have[k] < v).map(([k, v]) => `${Math.ceil(v - have[k])} ${resWord(k)}`);
    return short.length ? `${what} needs ${short.join(' and ')} more` : '';
  }

  untoast(end) { for (const c of [...this.el.toasts.children]) if (c.textContent.endsWith(end)) c.remove(); }
  toast(text, kind = '', stay = 3200, at = null, told = false) { text = tapped(keyed(text)); // told: it stands in the News already, or shall not
    stay = slow(stay);
    const box = this.el.toasts; if (stay >= 5000) stay = Math.max(stay, 4000 + 350 * text.split(/\s+/).length); // long enough to be read slowly
    const same = [...box.children].find((c) => c.textContent === text); if (same) { if (at && same.at) same.at = at; return; } // the same words about another place
    read(text, kind === 'bad');
    if (!told && (stay >= 5000 || at)) this.keep(text, kind, at);
    // Two lines at once: a third waits until there is room, at most twelve seconds. An answer to a click comes at once, and an alarm takes the place of a plain line.
    const most = innerHeight < 520 ? 1 : 2, now = performance.now(), wait = (this.later ||= []);
    if (most > 1 && box.children.length >= most && stay >= 4500 && !(kind === 'bad' && stay >= 12000 /* the game cannot be saved: never waits */) && !(kind === 'bad' && [...box.children].some((c) => !c.classList.contains('bad') && !c.keep))) { if (!wait.some((q) => q.text === text)) wait.push({ text, kind, stay, at, t: now, g: this.app.game }); if (wait.length > 3) wait.shift(); return; }
    const gone = (d) => { if (!d.isConnected) return; d.remove(); let q; while ((q = wait.shift())) if (q.g === this.app.game && performance.now() - q.t < 12000) { this.toast(q.text, q.kind, q.stay, q.at, true); break; } };
    const d = document.createElement('div');
    d.className = 'toast ' + kind;
    d.textContent = text;
    if (at) { d.at = at; d.classList.add('go'); d.title = 'Show me the place'; d.addEventListener('click', () => { this.show(d.at); gone(d); }); this.app.renderer.ping(at[0], at[1], kind === 'bad' ? '#ff5a4d' : '#f3c95b', 12); } // an eye stands on it: a click glides to the place it speaks of, and the small map blinks there
    box.appendChild(d);
    d.keep = stay >= 9000;
    while (box.children.length > most) ([...box.children].find((c) => !c.keep && c !== d && !(kind === 'bad' && c.classList.contains('bad'))) || [...box.children].find((c) => !c.keep && c !== d) || box.firstChild).remove();
    setTimeout(() => d.classList.add('leaves'), stay - 600); setTimeout(() => gone(d), stay);
  }

  // A box that begins on a message or on the goals is meant for the land: as soon as the mouse moves with a button held, the press is handed to the land where it began. A short click stays with the message.
  passOn(box) {
    let from = null; const land = this.app.renderer.canvas;
    box.addEventListener('pointerdown', (e) => { from = e.pointerType === 'mouse' && !e.target.closest('button, .fold') ? e : null; });
    addEventListener('pointermove', (e) => { if (!from) return; if (!e.buttons) { from = null; return; } if (Math.hypot(e.clientX - from.clientX, e.clientY - from.clientY) < 7) return;
      const f = from; from = null; land.dispatchEvent(new PointerEvent('pointerdown', { pointerId: f.pointerId, pointerType: 'mouse', button: f.button, buttons: e.buttons, clientX: f.clientX, clientY: f.clientY, bubbles: true, isPrimary: true, shiftKey: f.shiftKey, ctrlKey: f.ctrlKey })); });
    addEventListener('pointerup', () => { from = null; }); box.addEventListener('contextmenu', (e) => e.preventDefault());
  }
  // "Show me": the view glides to a place (the renderer's own gliding, js/render.js tour) and a ring opens there.
  show(at) { this.app.renderer.tour([{ x: at[0], y: at[1] }], true); }
  // The last messages can be read again: the News button on the lintel opens the list. Those that speak of a place lead there.
  keep(text, kind, at, ours) { // ours: not the words of the battle (js/tidings.js)
    const g = this.app.game; if (!g) return; this.anew(g); const last = this.news[this.news.length - 1];
    if (last && last.text === text) { last.t = g.time; if (at) last.at = at; } else this.news.push({ text, kind, at, ours, first: g.time < 3, t: g.time });
    while (this.news.length > 30) this.news.splice(Math.max(0, this.news.findIndex((m) => !m.first)), 1); // the first words, with the goal, stay the oldest line
    if (!$('news').hidden) this.showNews(true);
  }
  anew(g) { if (this.newsOf !== g) { this.newsOf = g; this.news = []; this.showNews(false); } } // another match
  showNews(on) {
    const box = $('news'); box.hidden = !on; $('btn-news').setAttribute('aria-expanded', on ? 'true' : 'false'); if (!on) return;
    box.innerHTML = this.news.length ? this.news.map((m, n) => `<p class="${m.kind}${m.at ? ' go' : ''}" data-n="${n}"${m.at ? ' title="Show me the place"' : ''}><time>${clock(m.t)}</time>${esc(m.text)}</p>`).reverse().join('') : '<p>No messages yet.</p>';
  }

  // The letters of the buttons for building and training, in the order they stand.
  press(k) {
    const n = LETTERS.indexOf(k), menu = this.lettered; // the villager's letters stay the same, whether a building stands in the menu or behind a group
    const b = n >= 0 && (menu ? menu.includes(byLetter(k)) && { dataset: { act: 'build', arg: byLetter(k) } } : this.el.cmds.querySelectorAll('[data-act="build"], [data-act="train"]')[n]);
    if (!b) return false;
    this.act(b.dataset.act, b.dataset.arg);
    return true;
  }

  // "Demolish" stands by itself in the last corner of the bar, away from the buttons that train, wherever there is room for that. The row of those in training counts with all the columns it takes, also when only one waits in it: else it was pushed off the end and all buttons shrank.
  aside() {
    const box = this.el.cmds, b = box.querySelector('.raze'); if (!b || b.dataset.at === String(innerWidth)) return; b.dataset.at = innerWidth; b.style.gridArea = ''; if (innerWidth < 561 || innerHeight < 521) return;
    const css = getComputedStyle(box), gap = parseFloat(css.columnGap) || 0, col = parseFloat((css.gridAutoColumns.match(/[\d.]+/g) || [])[css.gridAutoColumns.includes('minmax') ? 1 : 0]) + gap, n = Math.floor((box.clientWidth + gap) / col);
    const used = Math.max(0, ...[...box.children].filter((q) => q !== b).map((q) => { const at = (q.offsetLeft - box.firstElementChild.offsetLeft + gap) / col; return Math.round(q.classList.contains('queue') ? at + (+(getComputedStyle(q).gridColumnEnd.match(/\d+/) || [3])[0]) : at + q.offsetWidth / col); })); if (used < n) b.style.gridArea = `${innerWidth > 900 && !box.querySelector('.trade') ? 3 : 2} / ${n}`;
  }
  act(act, arg) {
    const app = this.app, g = app.game, inp = app.input;
    const sel = inp.selectedEnts();
    if (act === 'sort') { this.sort = arg; this.dirty = true; app.audio.play('click'); }
    else if (act === 'build') {
      const age = g.players[0].age, miss = g.missing(0, g.costFor(0, arg)), gone = barred(g, 0, arg), from = ageOf(BUILDINGS[arg], g.mission);
      if (from > age) { this.toast(`${nameOf(arg, age)}: needs the ${AGES[from].name}`); app.audio.play('error'); return; }
      if (gone) { this.toast(gone); app.audio.play('error'); return; }
      if (miss) { this.toast(this.lack(g.costFor(0, arg), nameOf(arg, age))); app.audio.play('error'); return; }
      inp.startPlacing(arg);
    } else if (act === 'train') {
      const from = g.mission ? 0 : (UNITS[arg] || IMPROVEMENTS[arg] || {}).age; if (from > g.players[0].age) { this.toast(`${queued(arg).name}: needs the ${AGES[from].name}`); app.audio.play('error'); return; }
      const blds = sel.filter((b) => b.kind === 'building' && b.owner === 0 && b.built && (g.trains(b).includes(arg) || (b.type === 'town' && arg.startsWith('age')) || offers(g, b).includes(arg)));
      if (!blds.length) return;
      blds.sort((a, b) => a.queue.length - b.queue.length);
      let err = g.cmdTrain(blds[0], arg);
      for (let n = 1; n < 5 && !err && inp.shift && UNITS[arg]; n++) { blds.sort((a, b) => a.queue.length - b.queue.length); if (g.cmdTrain(blds[0], arg)) break; } // with Shift five at once, or as many as can be paid
      if (err) { const what = queued(arg); this.toast((arg.startsWith('age') && !g.readyToAdvance(0) ? '' : this.lack(IMPROVEMENTS[arg] ? costNow(g, arg) : what.cost, what.name)) || err); app.audio.play('error'); } else app.audio.play('click');
      if (!err && UNITS[arg] && g.players[0].pop + (UNITS[arg].pop || 1) > g.players[0].popCap) this.toast(roomText(g), '', 6000); // said at once, not only when the man is ready and cannot come out
    } else if (act === 'sell' || act === 'buy') {
      const err = g.cmdTrade(0, act, arg);
      if (err) this.toast(err);
      app.audio.play(err ? 'error' : 'coins');
    } else if (act === 'study' || act === 'unstudy') { // the Vidyapitha: begin a study, or call a running one off
      const b = sel.find((e) => e.kind === 'building' && e.owner === 0 && e.def.studies && e.built);
      if (b && act === 'unstudy') { drop(g, b, arg); app.audio.play('click'); }
      else if (b) { const st = stateOf(g, 0, arg).state, err = st === 'done' ? '' : begin(g, b, arg); if (err) { this.toast((st === 'free' && this.lack(STUDIES[arg].cost, STUDIES[arg].name)) || err); app.audio.play('error'); } else if (st !== 'done') app.audio.play('click'); }
      this.sayStudy(arg);
    } else if (act === 'cancel') {
      const b = sel[0];
      if (b && b.kind === 'building') { const kind = b.queue[+arg]?.type; for (let n = b.queue.length - 1; kind && n >= 0; n--) if (b.queue[n].type === kind) { g.cmdCancel(b, n); break; } } // the last of that kind goes, he who is nearly ready stays
    } else if (act === 'roam') { const men = inp.ownUnits(); roam(g, men, !roams(men)); app.audio.play('order'); app.view.mode = null; }
    else if (act === 'stop') { roam(g, inp.ownUnits(), false); g.cmdStop(inp.ownUnits()); app.view.mode = null; }
    else if (act === 'lock') { if (g.cmdLock(sel.filter((e) => e.owner === 0), !!+arg)) app.audio.play(+arg ? 'gate_close' : 'click'); this.dirty = true; }
    else if (act === 'stance') { g.cmdStance(inp.ownUnits(), arg === 'ward' || arg === 'free' ? arg === 'ward' && 'ward' : !+arg); app.audio.play('click'); }
    else if (act === 'inside') { if (inp.view.mode === 'inside') { const men = inp.ownUnits().filter((u) => g.walksIn(u)); inp.view.mode = null; if (g.cmdEnter(men)) app.audio.play('order'); else { this.toast('No more room inside'); app.audio.play('error'); } } else { inp.view.amove = false; inp.view.mode = 'inside'; app.audio.play('click'); } this.dirty = true; }
    else if (act === 'out') { this.called = performance.now(); /* Demolish comes where this button was */ for (const b of sel) if (b.owner === 0 && b.guests) g.cmdOut(b); if (sel[0].type === 'town') g.allClear(0); app.audio.play('click'); }
    else if (act === 'bell') { if (g.ring(0)) app.audio.play('bell'); else { this.toast('No more room inside'); app.audio.play('error'); } }
    else if (act === 'amove') { app.view.amove = !app.view.amove; app.view.mode = null; }
    else if (act === 'guard' || act === 'patrol') { app.view.mode = app.view.mode === act ? null : act; app.view.amove = false; app.audio.play('click'); } // the next click says whom or where
    else if (act === 'front') { app.view.drawFront = arg === 'on' ? true : !app.view.drawFront; app.view.mode = null; if (arg !== 'on') app.audio.play('click'); } // the next drag of the right button draws the front
    else if (act === 'form') { const men = inp.ownUnits(); g.cmdForm(men, arg || null); app.audio.play('click'); if (arg && men.length > 1) app.cries.answer(g, men, 'go'); }
    else if (act === 'pace') { const men = inp.ownUnits().filter((u) => u.type !== 'villager'); g.cmdPace(men, !men.every((u) => u.vyuha && u.vyuha.rush)); app.audio.play('click'); }
    else if (act === 'lie') { const men = inp.ownUnits().filter((u) => u.type !== 'villager'); g.cmdLie(men, !men.every((u) => u.vyuha && u.vyuha.lie)); app.audio.play('click'); }
    else if (act === 'gather') app.view.gather = !app.view.gather;
    else if (act === 'delete') { if (performance.now() - (this.called || 0) > 700) app.deleteSelected(); } // a double tap that called people must not send them away
    else if (act === 'place') inp.place();
    else if (act === 'cancelPlace') inp.stopPlacing();
    else if (act === 'turn') inp.turnPlacing();
    else if (act === 'deselect') inp.setSelection([]);
    else if (act === 'home') app.goHome(true);
    else if (act === 'folk') { this.called = performance.now(); this.pickKind(arg, sel, inp); }
    else if (act === 'one') { const e = g.byId.get(+arg); if (e && !e.dead) inp.setSelection(inp.shift || inp.ctrl ? [...sel.filter((q) => q !== e), ...(sel.includes(e) ? [] : [e])] : [e]); } // one man who has a picture of his own; with Shift or Ctrl: this one too, or not this one
    else if (act === 'only') inp.setSelection(sel.filter((e) => (e.type === arg) !== !!(inp.shift || inp.ctrl))); // with Shift or Ctrl: all but these
    this.dirty = true;
  }

  fitNames(box) {
    for (const n of box.querySelectorAll('.cmd > span')) { // the name under a button is written smaller rather than cut off
      if (n.fit || !n.firstChild || n.firstChild.nodeType !== 3 || !n.clientWidth) continue; n.fit = true;
      const r = document.createRange(); r.selectNodeContents(n.firstChild); const need = r.getBoundingClientRect().width / (this.app.scale || 1), room = n.clientWidth - 1;
      if (need > room) { const px = parseFloat(getComputedStyle(n).fontSize) * room / need; n.style.fontSize = Math.max(8, Math.floor(px * 10) / 10) + 'px'; if (px < 8) { n.style.transformOrigin = '0 0'; n.style.transform = `scaleX(${(px / 8).toFixed(3)})`; } } // a very long one stands closer as well
      if (n.closest('.royal')) for (let px = parseFloat(getComputedStyle(n).fontSize); px > 8 && r.getBoundingClientRect().height / (this.app.scale || 1) > n.clientHeight + 1; px -= .5) { n.style.fontSize = px - .5 + 'px'; n.style.lineHeight = px - .5 + 'px'; } // the name of a lord wraps: where three words take three lines, they are written smaller until all of them stand under the button
    }
  }
  // A press on a kind in the panel on the left (kinds() below). Of several chosen kinds: only this one; else everybody of this kind. With Shift or Ctrl: these too, or without them.
  pickKind(arg, sel, inp) {
    const all = this.app.game.ents.filter((e) => this.folk(e) === arg || (arg === 'villager' && e.type === arg && this.folk(e))), own = inp.ownUnits(), here = own.filter((e) => e.type === arg);
    const men = inp.shift || inp.ctrl ? (here.length ? own.filter((e) => e.type !== arg) : [...own, ...all]) : here.length && here.length < own.length ? here : all;
    inp.setSelection(men); this.byKind = men.map((e) => e.id).join();
    const now = performance.now(), twice = this.lastKind && this.lastKind.k === arg && now - this.lastKind.t < 450; this.lastKind = { k: arg, t: now }; if (twice && !inp.shift && !inp.ctrl) this.app.goTo(all.filter((e) => !e.housed)); // a double click: to the place where they are
  }
  // On a computer the kinds of soldiers stand in the panel on the left and nowhere else, whether anybody is chosen or not; orders stand in the middle.
  // A kind keeps the place it got when it was first seen, so nothing moves under the pointer; one of which nobody is left stays there, dark. A phone has no room for this: there they share the row of buttons.
  kinds(sel, now, pic) {
    const g = this.app.game, n = {}, hp = {}, full = {}, chosen = {}, slots = this.kindSlots || (this.kindSlots = new Set());
    for (const e of g.ents) if (this.folk(e)) { const t = e.type; n[t] = (n[t] || 0) + 1; hp[t] = (hp[t] || 0) + Math.max(0, e.hp); full[t] = (full[t] || 0) + e.maxHp; }
    for (const t of ['villager', ...Object.keys(UNITS)]) if (n[t]) slots.add(t);
    for (const e of sel) chosen[e.type] = (chosen[e.type] || 0) + 1;
    return '<div id="kinds">' + [...slots].map((t) => {
      const many = n[t] || 0, well = many ? Math.round(hp[t] / full[t] * 100) : 0, name = esc(UNITS[t].name), say = !many ? (UNITS[t].hero ? `${name} is not in the field` : `No ${name} is in the field`) : `${chosen[t] && Object.keys(chosen).length > 1 ? `Keep only the chosen: ${name}` : `Select ${UNITS[t].hero ? '' : 'every '}${name}`}. With Shift: ${chosen[t] ? 'leave them out' : 'these too'}`;
      now['n' + t] = chosen[t] || many; now['h' + t] = well;
      return `<button class="cmd folk${royal(t)}${many ? '' : ' none'}${chosen[t] ? ' on' : ''}" type="button" data-act="folk" data-arg="${t}" data-hint="${say}" aria-label="${say}">${pic('unit', t)}<div class="hp ${well < 30 ? 'low' : well < 60 ? 'mid' : ''}"><i data-v="h${t}"></i></div><span>${esc(brief(UNITS[t].name))}<b data-v="n${t}"></b></span></button>`;
    }).join('') + '</div>';
  }

  // What one of the player's people is counted as when nothing is selected: villagers by their work, soldiers by their kind.
  folk(e) {
    if (e.kind !== 'unit' || e.owner !== 0 || e.dead || (e.def.unarmed && e.fled)) return ''; // drivers and their carts go their own way
    if (e.type !== 'villager') return e.type;
    let o = e.order; while (o && o.then) o = o.then;
    return !o ? 'idle' : o.t === 'gather' ? o.res : o.t === 'build' ? 'build' : 'about';
  }

  // The bud between plus and minus. north: degrees clockwise from the top (js/lands.js); undefined in a land that was never measured, there the rosette of the frame shows.
  pointNorth(north) {
    const q = $('north'); q.hidden = !Number.isFinite(north);
    if (!q.hidden) q.style.backgroundPositionX = `${(((Math.round(north / 15) % 24) + 24) % 24) / 23 * 100}%`;
  }

  update(dt) {
    this.t -= dt;
    if (this.t > 0 && !this.dirty) return;
    this.t = 0.2;
    const app = this.app, g = app.game, p = g.players[0];
    for (const r of RES) this.resEl[r].textContent = Math.floor(p.res[r]);
    if (this.of !== g) { this.of = g; this.age = p.age; this.anew(g); this.slots = new Set(); this.kindSlots = null; this.byKind = null; $('herald').hidden = true; this.pointNorth(g.map.north); }
    if (p.age > this.age) { this.age = p.age; this.herald(p.age); }
    const trim = String(p.age);
    if (document.body.dataset.trim !== trim) document.body.dataset.trim = trim;
    quarry(+trim); if (g.advancing(0)) quarry(p.age + 1);
    $('hud').classList.toggle('march', !!(g.mission && g.mission.nobuild && g.mission.notrain) || !g.ents.some((e) => e.owner === 0 && !e.dead && (e.kind === 'building' || e.type === 'villager'))); // an army without a town
    $('hud').classList.toggle('bare', !!(g.mission && g.mission.nobuild) && RES.every((r) => !p.res[r])); // masons, but nothing to pay with
    const v = app.view, over = v.hover, own = app.input.ownUnits();
    const cur = v.placing ? 'build' : own.length && ((over && over.owner >= 0 && g.foe(0, over.owner) && !over.fled && !v.mode) || v.amove || v.mode === 'patrol') ? 'attack' : over && (over.kind === 'node' || over.kind === 'beast') && own.some((u) => (over.def.wet ? u.def.fishes : u.type === 'villager')) ? 'gather' : '';
    if (app.renderer.canvas.dataset.cur !== cur) app.renderer.canvas.dataset.cur = cur;
    $('hud').classList.toggle('placing', !!v.placing); // a building in the hand: the buttons under the goals let the click through to the ground
    this.el.pop.textContent = p.pop + '/' + p.popCap;
    this.el.pop.parentElement.classList.toggle('warn', p.pop >= p.popCap);
    const most = g.popMostOf(0), room = `${p.pop} people, room for ${p.popCap}. ` + (p.popCap < most ? `Houses make room${g.mission ? '' : `, up to ${most} in the ${AGES[p.age].name}`}.` : roomText(g));
    if (this.el.pop.parentElement.title !== room) this.el.pop.parentElement.title = room;
    const m = Math.floor(g.time / 60), s = Math.floor(g.time % 60);
    this.el.clock.firstChild.textContent = m + ':' + String(s).padStart(2, '0');
    const due = g.mission && g.mission.count && g.mission.count(g), box = $('count'), line = due ? `${due.text} in ${clock(due.left)}` : ''; if (box.hidden !== !due) box.hidden = !due; if (due && box.firstChild.textContent !== line) { box.firstChild.textContent = line; box.classList.toggle('soon', due.left < 60); } // how long the village can still be built
    let idle = 0, army = 0;
    for (const e of g.ents) {
      if (e.kind !== 'unit' || e.owner !== 0 || e.dead) continue;
      if (e.housed) continue; if (e.type === 'villager') { if (!e.order) idle++; } else if (!(e.def.unarmed && e.fled) && !e.keeps && !e.def.fishes && !e.def.caravan && !g.ruler(e)) army++;
    }
    $('idle-count').textContent = idle; this.works.update(g);
    $('btn-idle').classList.toggle('alert', idle > 0);
    $('army-count').textContent = army;
    $('btn-box').classList.toggle('on', app.view.boxMode);
    if (this.brief === undefined) { let was = null; try { was = localStorage.getItem(GOALS); } catch (e) { /* storage unavailable */ } this.pinned = was === 'shown'; this.brief = small(); }
    if (!small()) this.brief = !this.openGoals(g); // on a phone the first task only; a tap opens the rest
    if (g.mission) { // the words change every second, the buttons must stay as they are, or nobody could press them
      const box = $('tasks'); if (!box.querySelector('.does')) { box.innerHTML = '<div class="asks"></div><i class="fold" role="button" tabindex="0"></i><div class="does"></div>'; box.sig = null; }
      if (box.classList.contains('brief') !== !!this.brief || !box.querySelector('.fold').title) { box.classList.toggle('brief', !!this.brief); const f = box.querySelector('.fold'); f.title = this.brief ? 'Show the goals' : 'Hide the goals'; f.setAttribute('aria-label', f.title); }
      this.setHtml(box.firstChild, `<b>${g.mission.title}</b>` + tapped(this.taskLines(g)), {});
      this.setHtml(box.lastChild, this.places(g, (g.mission.acts && g.mission.acts(g)) || []).map((a) => `<button type="button" class="plain" ${a.off ? 'disabled style="visibility: hidden"' : `data-do="${a.key}"`}>${esc(a.label)}</button>${a.says && !a.off ? `<p class="how">${esc(a.says)}</p>` : ''}`).join(''), {});
      const asks = box.firstChild, key = g.mission.title + this.brief + innerWidth; if (this.stood?.key !== key || !box.lastChild.firstChild) { this.stood = { key, tall: 0 }; asks.style.minHeight = ''; } // while there is a button it never jumps up under the pointer when a line above it goes
      const end = asks.lastElementChild; if (box.lastChild.firstChild && end) { const tall = end.offsetTop + end.offsetHeight - asks.offsetTop, now = performance.now(); if (tall >= this.stood.tall || (now - this.stood.t > 6000 && !box.lastChild.matches(':hover'))) { this.stood.tall = tall; this.stood.t = now; asks.style.minHeight = tall + 'px'; } } // and closes the gap six seconds later, but never while the pointer is on a button
    }
    else { // the goal of an open match, and under it a finished wonder: its clock is on the screen for both sides
      const all = g.ents.filter((e) => e.def.sacred && e.built && !e.dead), clock = (t) => Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0'), box = $('tasks'), goal = app.tidings.goal(g); box.hidden = false;
      if (box.classList.contains('brief') !== !!this.brief) box.classList.toggle('brief', !!this.brief); const say = this.brief ? 'Show the goal' : 'Hide the goal';
      this.setHtml(box, `<b>${goal.title}</b>${goal.lines.slice(0, this.brief ? (small() ? 1 : 0) : 9).map((t) => `<p>${esc(t)}</p>`).join('')}${all.map((e, n) => `<b>${royalTent(e) ? 'Royal Tent' : nameOf(e.type, e.style)} of ${PLAYERS[e.owner].name}</b><span data-v="w${n}"></span>`).join('')}<i class="fold" role="button" tabindex="0" title="${say}" aria-label="${say}"></i>`,
        Object.fromEntries(all.map((e, n) => ['w' + n, e.held ? `Stopped at ${clock(e.count)}: ${e.owner && g.sides < 3 ? 'your' : 'enemy'} soldiers hold the ground` : `${e.owner ? PLAYERS[e.owner].name + ' wins' : 'You win'} in ${clock(Math.ceil(e.count))}`])));
    }
    this.renderPanels();
    this.dirty = false;
  }

  // A button that goes leaves its place empty for a few seconds, and as long as the pointer is on the buttons: the next one does not slip under a hand that is about to press.
  places(g, acts) {
    const now = performance.now(), was = this.acted?.of === g ? this.acted.list : [], over = $('tasks').querySelector('.does')?.matches(':hover'), out = acts.map((a) => ({ ...a, t: now }));
    was.forEach((a, k) => { if (!out.some((b) => b.key === a.key) && (over || now - a.t < 4000) && was.slice(k + 1).some((b) => !b.off && acts.some((c) => c.key === b.key))) out.splice(Math.min(k, out.length), 0, { ...a, off: true }); });
    this.acted = { of: g, list: out }; return out;
  }
  // The goals are hidden or shown again with the carved minus and plus; a computer remembers it for the next battle.
  // On a computer the goals are short by themselves: the title, the first line and whatever is in danger. All of them stand there for a moment when the battle begins and when one of them is new, while the mouse rests on them, and for as long as the player has opened them with the arrow.
  openGoals(g) {
    const now = performance.now(), words = (g.mission ? g.mission.tasks(g).map((t) => (t.count ? '' : t.text || t)) : this.app.tidings.goal(g).lines).map((t) => String(t).replace(/[\d:%]+/g, '')).join('|');
    if (this.asked?.g !== g) this.asked = { g, words, till: now + 40000, soon: now + 14000, next: 0 }; // open for 40 seconds, or until the first deed: something is chosen
    else if (this.asked.words !== words && now > this.asked.next) { this.asked.words = words; this.asked.till = Math.max(this.asked.till, now + 7000); this.asked.next = now + 25000; }
    if (this.asked.soon && this.app.view.selected.size) { this.asked.till = Math.max(now, this.asked.soon); this.asked.soon = 0; }
    return this.pinned || this.over || now < this.asked.till;
  }
  foldGoals(on = !this.brief) { this.brief = on; if (!small()) { this.pinned = !on; this.over = false; if (this.asked) this.asked.till = 0; } this.dirty = true; if (!small()) try { localStorage.setItem(GOALS, on ? 'hidden' : 'shown'); } catch (e) { /* storage unavailable */ } }
  // All tasks on a computer. On a phone the first one, and under it in few words whatever can lose the battle: risks(g) of the battle, or without that what its tasks say of it.
  taskLines(g) {
    const m = g.mission, own_ = m.tasks(g), all = firstLine(g, own_), own = m.risks && m.risks(g).filter(Boolean), chips = (l) => (l.length ? `<p class="risks">${l.map((r) => `<span${r.bad ? ' class="bad"' : ''}>${esc(r.text)}</span>`).join('')}</p>` : '');
    if (this.brief && !small()) return all.slice(0, 1).map((t) => this.taskLine(t)).join('') + all.slice(1).filter((t) => t.bad && t.bar !== undefined && t.bar < .5).slice(0, 1).map((t) => this.taskLine(t)).join('');
    if (!this.brief) return all.filter((t) => !t.count).slice(0, all.length > own_.length ? 10 : 9).map((t) => this.taskLine(t)).join('') + (own ? chips(own.filter((r) => r.more)) : '');
    const LIFE = /must live|alive|\bsafe \(/i, guess = () => all.slice(1).map((t) => (typeof t === 'string' ? { text: t } : t)).filter((t) => t.text.length < 60 && (LIFE.test(t.text) || /\bhold|standing|lost:|slipped|got through|until|in \d+:\d\d|^(grain|water)\b(?! in his)/i.test(t.text)))
      .sort((a, b) => LIFE.test(b.text) - LIFE.test(a.text)).slice(0, 4).map((t) => ({ text: t.text.replace(/^Keep (.+?) (alive|safe)/, '$1').replace(' must live', '').replace(/ \((\d+%)\)$/, ' $1'), bad: t.bad }));
    return all.slice(0, 1).map((t) => this.taskLine(t)).join('') + chips(own || guess());
  }

  // One task of a battle: words, or { text, bar: 0 to 1, bad } with a bar under them (bad: it is the enemy's, or a danger).
  taskLine(t) {
    if (typeof t === 'string') return `<p>${esc(t)}</p>`;
    return `<p${t.bad && t.bar === undefined ? ' class="bad"' : ''}>${esc(t.text)}</p>` + (t.bar === undefined ? '' : `<div class="gauge${t.bad ? ' bad' : ''}"><i style="width:${Math.round(Math.max(0, Math.min(1, t.bar)) * 50) * 2}%"></i></div>`);
  }

  // Portraits are cut from the sprite sheets, so they are filled in after the markup is on the page.
  fillPics(root) {
    for (const i of root.querySelectorAll('img[data-pic]')) i.src = this.app.sprites.icon(...i.dataset.pic.split(':'));
  }
  // Put markup on the page only when it changed; numbers that change all the time are set apart, so buttons are not replaced under a finger.
  // What can be bought here once for the whole side (js/improve.js): picture, and in words what it does.
  improvements(g, b, btns) {
    for (const k of offers(g, b)) {
      const m = { ...IMPROVEMENTS[k], cost: costNow(g, k) }, say = esc(this.short(m.cost, `${m.name} (${costText(m.cost)}). ${m.does}. ${m.desc}`));
      btns.push(`<button class="cmd gain${g.canAfford(0, m.cost) ? '' : ' poor'}" type="button" data-act="train" data-arg="${k}" data-hint="${say}" aria-label="${say}"><img src="${kept(`assets/ui/i_${IMPROVEMENTS[k].pic || k}.png`)}" alt=""><b>${esc(m.short)}${costTag(m.cost, g.players[0].res)}</b></button>`);
    }
    for (const k of offers(g, b, true)) { const m = IMPROVEMENTS[k], say = esc(`${m.name} (${costText(m.cost)}). Needs the ${AGES[m.age].name}. ${m.does}.`); btns.push(`<button class="cmd gain poor shut" type="button" aria-disabled="true" data-act="train" data-arg="${k}" data-hint="${say}" aria-label="${say}"><img src="${kept(`assets/ui/i_${IMPROVEMENTS[k].pic || k}.png`)}" alt=""><b>${esc(m.short)}<em class="lock">${needs(AGES[m.age].name)}</em>${costTag(m.cost, g.players[0].res)}</b></button>`); }
  }
  // The board of studies of the Vidyapitha b (null: shut): a strip of carved stone above the bar, one column for each subject. Each study is a stone tile with its picture and its name beside it.
  // Its tile is lit while it is studied, with a strip that fills; a small inlaid mark when it is known; dim while it waits for an age or for another study (pointing at it says why).
  studies(g, b) {
    const box = this.el.studies, side = box.firstChild;
    if (box.hidden !== !b) {
      box.hidden = !b; document.body.classList.toggle('learning', !!b);
      if (b) { // the building stays in sight above the strip
        this.sayStudy(''); side.firstChild.textContent = b.def.name; const R = this.app.renderer, top = box.getBoundingClientRect().top, y = R.project(b.x, b.y)[1];
        if (top > 0 && y > top - 70) { R.cam.y += (y - (top - 130)) / R.cam.zoom; R.clampCam(); }
      }
    }
    if (!b) return;
    const p = g.players[0], run = running(g, 0), vals = {}, n = `${run.length} of ${MOST}`, count = side.children[1].lastChild; if (count.textContent !== n) { count.textContent = n; side.children[2].firstChild.style.setProperty('--v', (100 * run.length / MOST) + '%'); }
    const one = (k) => {
      const s = STUDIES[k], st = stateOf(g, 0, k), poor = st.state === 'free' && !g.canAfford(0, s.cost); let line = costTag(s.cost, p.res);
      if (st.state === 'done') line = '<em class="known">Known</em>';
      else if (st.state === 'runs') { vals['t' + k] = clock(st.left); vals['p' + k] = Math.round(st.part * 100); line = `<span class="bar"><i data-v="p${k}"></i></span><em class="runs" data-v="t${k}"></em>`; }
      else if (st.state === 'age') line = `<em class="lock">${needs(AGES[s.age].name)}</em>`;
      else if (st.state === 'full') line = `<em class="lock">${MOST} at once is the most</em>`;
      else if (st.state === 'needs') line = `<em class="lock">Needs ${esc(STUDIES[s.needs].name)}</em>`;
      return `<button class="study ${st.state}${poor ? ' poor' : ''}" type="button" data-act="${st.state === 'runs' ? 'unstudy' : 'study'}" data-arg="${k}" aria-label="${esc(s.name + '. ' + s.does)}"><span class="cmd${st.state === 'runs' ? ' on' : poor || st.state === 'age' || st.state === 'needs' || st.state === 'full' ? ' poor' : ''}"><img src="${kept(`assets/ui/i_${STUDIES[k].pic || k}.png`)}" alt=""></span><span class="what"><b>${esc(s.name)}</b>${line}</span></button>`;
    };
    this.setHtml(box.lastChild, ROWS.map((r) => `<div class="col"><div class="sub"><b>${esc(r.name)}</b> <span>${esc(r.says)}</span></div>${Object.keys(STUDIES).filter((k) => STUDIES[k].row === r.key).map(one).join('')}</div>`).join(''), vals);
  }
  // Beside the board: the study the pointer is on, in full.
  sayStudy(k) {
    const s = STUDIES[k], says = this.el.studies.firstChild.lastChild, g = this.app.game; if (!s) { says.textContent = 'Many studies run side by side, each in its own time. Point at one to read what it gives; click to begin it. Click a running one to call it off: the cost comes back.'; return; }
    const p = g.players[0], st = stateOf(g, 0, k).state, why = { free: this.short(s.cost, '').trim(), age: `Needs the ${AGES[s.age].name}.`, needs: `Needs ${s.needs ? STUDIES[s.needs].name : ''} first.`, full: `${MOST} studies are running: wait until one is finished.`, runs: 'Being studied. Click to call it off: the cost comes back.', done: 'Your kingdom knows this.' }[st] || '';
    says.innerHTML = `<b>${esc(s.name)}</b> ${costTag(s.cost, p.res)} <span class="time">${Math.round(timeOf(p, k))} s</span><br>${esc(s.does)}. ${esc(s.desc)}${why ? ` <em>${esc(why)}</em>` : ''}`;
  }
  // What stands in the queue of a building; a touch on it takes it back.
  queue(first, sel, btns, vals) {
    if (!first.queue.length || sel.length > 1) return;
    const rows = []; first.queue.forEach((q, n) => { const r = rows.find((r) => r.type === q.type); if (r) r.many++; else rows.push({ type: q.type, t: q.t, n, many: 1 }); }); // all of one kind share one picture with their number
    btns.push('<div class="queue">' + rows.map((q) => {
      const what = queued(q.type), name = esc(what.name), kind = q.type, n = q.n, says = `${name}, ${Math.round(what.time)} seconds each. Click to take one back.`;
      vals['q' + n] = n === 0 ? Math.round(100 - Math.min(100, (q.t / what.time) * 100)) : 100; if (n === 0) vals.qt = clock(what.time - q.t); if (q.many > 1) vals['qn' + n] = String(q.many);
      const img = UNITS[kind] ? `<img data-pic="unit:${kind}:0" alt="">` : IMPROVEMENTS[kind] ? `<img src="${kept(`assets/ui/i_${IMPROVEMENTS[kind].pic || kind}.png`)}" alt="">` : `<img data-pic="building:town:0:${kind.slice(3)}" alt="">`;
      return `<button class="chip q" type="button" data-act="cancel" data-arg="${n}" data-hint="${says}" title="${says}">${img}<i data-v="q${n}"></i>${n === 0 ? '<b class="left" data-v="qt"></b>' : ''}${q.many > 1 ? `<b class="many" data-v="qn${n}"></b>` : ''}</button>`;
    }).join('') + '</div>');
  }
  setHtml(el, html, values) {
    const sig = LOOK.key + this.app.sprites.ages + html;
    if (el.sig !== sig && this.held && el !== $('tasks') && el.className !== 'asks') return;
    if (el.sig !== sig) { el.sig = sig; el.innerHTML = html; this.fillPics(el); el.vals = {}; }
    for (const k in values) {
      if (el.vals[k] === values[k]) continue;
      el.vals[k] = values[k];
      const t = el.querySelector(`[data-v="${k}"]`);
      if (t) { if (t.tagName === 'I') t.style.setProperty('--v', values[k] + '%'); else t.textContent = values[k]; }
    }
  }

  renderPanels() {
    const app = this.app, g = app.game, v = app.view, inp = app.input;
    BUILDINGS.market.unseen = !app.sprites.man.buildings.market; // nobody builds one before its picture is there
    const sel = inp.selectedEnts();
    const first = sel[0];
    const mine = first && first.owner === 0;
    const look = LOOK.key + app.sprites.ages;
    if (this.look !== look) { this.look = look; this.fillPics($('quick')); }
    const pic = (kind, type, owner = 0) => `<img data-pic="${kind}:${type}:${owner}" alt="">`, broad = (type, at) => `<img data-pic="building:${type}:0:${at}:wide" alt="">`;
    const ico = (name) => `<img src="${kept('assets/ui/' + (/^(food|wood|stone|iron)$/.test(name) ? `g_${name}_l.webp` : name === 'dismiss' ? 'g_dismiss.webp' : `i_${name}.png`))}" alt="">`;
    // ---- command buttons
    const btns = [], vals = {};
    let menu = null; this.lettered = null;
    const who = sel.map((e) => e.id).join(); const other = who !== this.openFor; this.openFor = who; const barFor = `${who} ${innerWidth} ${innerHeight}`; if (this.menu?.of !== barFor) this.menu = { of: barFor, all: new Map(), shut: null }; // all: the buildings in the order of their places, and whether each is a wide button
    const btn = (act, arg, img, label, hint, cls = '', cost = null, lock = '') => { if (cost && !lock) hint = this.short(cost, hint); hint = keyed(hint);
      btns.push(`<button class="cmd ${cls}${cost && (AGES[arg.slice(3)] || cost.food > 999) ? (cost.food > 999 ? ' wide vast' : ' wide') : ''}"${lock ? ' aria-disabled="true"' : ''} type="button" data-act="${act}" data-arg="${arg || ''}" data-name="${esc(label)}" data-hint="${esc(hint)}" aria-label="${esc(hint.startsWith(label) ? hint : label + '. ' + hint)}">` +
        img + `<span>${esc(cost && !AGES[arg.slice(3)] ? brief(label) : label)}${lock ? `<em class="lock">${needs(lock)}</em>` : ''}${cost ? costTag(cost, g.players[0].res) : ''}</span></button>`); };
    let hint = ''; const roomy = innerWidth > 900 && innerHeight > 520; // the kinds have their panel on the left
    const age = g.players[0].age, all = innerWidth > 1500 && innerHeight > 520, soon = (d) => { const a = ageOf(d, g.mission); return a > age && (all || a === age + 1) ? AGES[a].name : ''; }; // soon: the name of the age it waits for; a narrow bar has room for what the next age brings only
    if (v.placing) {
      const pl = v.placing, own = nameOf(pl.type, age), plain = BUILDINGS[pl.type].name, name = own.includes(plain) || pl.plan ? own : `${plain} (${own})`, touch = matchMedia('(pointer: coarse)').matches;
      if (pl.plan) {
        hint = touch ? (pl.a ? `Tap where the ${name} ends, or drag either end. Then press the hammer.` : `Tap where the ${name} begins.`)
          : pl.a ? `Click where the ${name} ends. Right-click starts over.` : `Click where the ${name} begins, or press and drag along the row. Right-click or Escape when you are done.`;
      } else hint = touch ? 'Choose where to build the ' + name + ': tap the map, then press the hammer.' : 'Click the ground for the ' + name + '. Right-click or Escape puts it away.' + (BUILDINGS[pl.type].door ? ` ${keyFor('r').toUpperCase()} turns it.` : '');
      if (!pl.plan || touch) btn('place', '', ico('build'), 'Build here', pl.ok ? 'Build the ' + name + ' at the marked spot' : (!pl.plan && pl.tx !== undefined && g.whyNot(0, pl.type, pl.tx, pl.ty)) || 'It cannot stand here', pl.ok ? 'plate go' : 'plate poor');
      if (BUILDINGS[pl.type].door) btn('turn', '', pic('building', pl.type.slice(0, -1) + (pl.type.endsWith('_x') ? 'y' : 'x')), 'Turn', 'Turn the gate the other way (R)', 'plate');
      btn('cancelPlace', '', ico(pl.done ? 'build' : 'cancel'), pl.done ? 'Done' : 'Cancel', 'Stop placing this building', 'plate');
    } else if (mine && first.kind === 'unit') {
      const units = sel.filter((e) => e.kind === 'unit');
      const shelter = () => { const on = units.some((u) => g.walksIn(u)) && g.ents.some((b) => b.owner === 0 && !b.def.boat && g.shelters(b)); if (on) btn('inside', '', ico('inside'), 'Go inside', 'Press, then click on a hall, tower, fort or house. Press twice for the nearest. Inside they are safe and get well, and from a hall, tower or fort more arrows fly.', 'plate' + (v.mode === 'inside' ? ' on' : '')); return on; };
      const narrow = innerWidth < 561, M = this.menu; if (narrow && M.front !== false) { M.front = shelter() || !!M.front; if (M.front && !btns.length) btns.push(EMPTY); } // on an upright phone it is seen without a swipe, and what stands behind it stays where it is
      const work = units.filter((u) => u.type === 'villager'), mixed = roomy && work.length > 0 && work.length < units.length && !(g.mission && g.mission.nobuild);
      if (mixed ? other : this.sort === 'orders') this.sort = mixed && work.length < units.length - work.length ? 'orders' : this.sort && this.sort !== 'orders' ? this.sort : 'town'; // one soldier among many villagers does not hide the buildings
      if ((mixed || work.length === units.length) && !(g.mission && g.mission.nobuild)) { // on a phone with soldiers among them the orders of the army stand here: there both have no room beside each other
        const homeless = g.homes() && !g.active.some((e) => e.type === 'town' && e.owner === 0 && !e.dead); // his hall has fallen: a new one stands first
        const start = btns.length;
        if (roomy) { // on a computer: each its own place for ever (js/places.js) in the tray of its kind; what this battle never allows is left out
          const all = shown(g).filter((t) => shut(g, t) !== 'Not in this battle'), cells = (l) => l.reduce((n, t) => n + (g.costFor(0, t).food > 999 ? 2 : 1), 0), trays = SORTS.map(([key]) => all.filter((t) => trayOf(t) === key)), there = SORTS.filter(([key], n) => (key === 'orders' ? mixed : trays[n].length)); this.lettered = all;
          if (homeless && other) this.sort = 'town'; if (!there.some(([key]) => key === this.sort)) this.sort = there.length ? there[0][0] : 'town';
          btns.push(`<div class="sorts row" role="group" aria-label="What to build">${there.map(([key, label, kind, says]) => `<button type="button" data-act="sort" data-arg="${key}" data-hint="${esc(says)}" aria-pressed="${key === this.sort}"${key === 'town' && homeless ? ' class="glows"' : ''}>${kind ? pic('building', kind) : ico('amove')}<b>${label}</b></button>`).join('')}</div>`);
          if (this.sort !== 'orders') { const mine = all.filter((t) => trayOf(t) === this.sort), most = Math.max(...trays.map(cells)); for (const t of mine) {
          const d = BUILDINGS[t], name = nameOf(t, age), cost = g.costFor(0, t), gone = taken(g, 0, t), why = shut(g, t), lock = gone ? `${gone.split(' ')[0]} has it` : why.replace('Needs the ', ''), glows = (t === 'house' && g.players[0].pop >= g.players[0].popCap && g.players[0].popCap < g.popMostOf(0)) || (t === 'town' && homeless);
          btn('build', t, cost.food > 999 ? broad(t, Math.max(age, d.age || 1)) : pic('building', t), name, `${name} (${costText(cost)}${d.line ? ' for each piece' : ''}). ${gone ? gone + '. ' : why ? why + '. ' : ''}${d.desc}`, (why || gone ? 'poor shut' : g.canAfford(0, cost) ? '' : 'poor') + (glows && !why ? ' glows' : ''), cost, lock);
          }
          for (let n = cells(mine); n < Math.ceil(most / 3) * 3; n++) btns.push(EMPTY); } // the same breadth in every tray: Stop and Delete never move
        } else {
          const places = this.menu.all, order = homeless ? ['town', ...BUILD_MENU.filter((k) => k !== 'town')] : BUILD_MENU; // whatever opens later comes at the end, and nothing changes its place
          for (const t of [...places.keys(), ...order.filter((k) => !places.has(k))]) {
            const d = BUILDINGS[t], name = nameOf(t, age), cost = g.costFor(0, t);
            if ((g.mission && g.mission.builds && !g.mission.builds.includes(t) && t !== 'town') || (ageOf(d, g.mission) > age && (g.mission || !soon(d))) || (d.sacred && (g.mission || g.wonderOf(0))) || (barred(g, 0, t) && !taken(g, 0, t)) || (d.wharf && !navigable(g)) || (t === 'market' && BUILDINGS.market.unseen) || (d.studies && (BUILDINGS.vidya.unseen || (g.mission && !g.mission.learns)))) { if (places.has(t)) btns.push(EMPTY.replace('cmd', places.get(t) ? 'cmd wide' : 'cmd').replace('<i ', `<i data-arg="${t}" `)); continue; }
            const gone = taken(g, 0, t); // it cannot be built now: the button says why
            if (gone) { if (!places.has(t)) places.set(t, true); btns.push(`<button class="cmd${places.get(t) ? ' wide' : ''} poor gone" type="button" data-act="build" data-arg="${t}" data-hint="${esc(gone)}" aria-label="${esc(gone)}">${places.get(t) ? broad(t, age) : pic('building', t)}<span>${esc(gone.split(' ')[0])} has it</span></button>`); continue; }
            const shut = soon(d); btn('build', t, cost.food > 999 ? broad(t, Math.max(age, d.age || 1)) : pic('building', t), name, `${name} (${costText(cost)}${d.line ? ' for each piece' : ''}). ${shut ? `Needs the ${shut}. ` : ''}${d.desc}`, (shut ? 'poor shut' : g.canAfford(0, cost) ? '' : 'poor') + (t === 'house' && g.players[0].pop >= g.players[0].popCap && g.players[0].popCap < g.popMostOf(0) ? ' glows' : ''), cost, shut); if (!places.has(t)) places.set(t, cost.food > 999);
          }
        }
        menu = [start, btns.length];
        hint = 'Villagers: pick a building, or send them to trees, groves, rocks and mines.';
      }
      if (units.some((u) => u.type !== 'villager' && !u.def.caravan) && (!mixed || this.sort === 'orders')) {
        btn('amove', '', ico('amove'), 'Attack', 'Attack-move: march to a point and fight everything on the way (Q)', 'plate' + (v.amove ? ' on' : ''));
        const firm = units.every((u) => u.type === 'villager' || u.firm); // one name for the button, always; it is lit while they do so
        btn('stance', firm ? 1 : 0, ico('hold'), 'Hold', firm ? 'Hold ground: they stand and strike what comes near. Press: they run after the enemy again.' : 'Hold ground: they stay where they are, strike what comes near and run after nobody.', 'plate' + (firm ? ' on' : ''));
        const men = units.filter((u) => u.type !== 'villager'), order = (act, arg, icon, label, text, key, on) => { btn(act, arg, ico(icon), label, text, 'plate' + (on ? ' on' : '')); btns[btns.length - 1] = btns[btns.length - 1].replace('<button ', `<button data-key="${key}" `); };
        const ward = men.every((u) => u.ward); order('stance', ward ? 'free' : 'ward', 'fort', 'Defend', ward ? 'Defend: they meet whoever comes near, and go back to their place. Press: they run after the enemy again.' : 'Defend: they meet whoever comes near, a few steps from their place, and then go back to it. They run after nobody.', 'e', ward);
        // the orders of js/orders.js
        order('guard', '', 'guard', 'Guard', 'Guard: then click one of your own people, a building or a place. They go with it, strike whoever strikes it or comes near, and return to it. A right click on one of your own does the same.', 'g', v.mode === 'guard');
        order('patrol', '', 'patrol', 'Patrol', 'Patrol: then click a place. They go to and fro between here and there and fight what they meet. With Shift: more places.', 't', v.mode === 'patrol');
        if (men.every((u) => u.def.scouts)) order('roam', '', 'scout', 'Auto', roams(men) ? 'Auto: he rides about by himself and looks for dark country. Press: he stops.' : 'Auto: he rides about the whole land by himself, keeps away from arrows, and comes home when all has been seen.', 'r', roams(men));
        const wait = men.every((u) => u.vyuha && u.vyuha.lie), rush = men.every((u) => u.vyuha && u.vyuha.rush);
        order('lie', '', 'wait', 'Wait', wait ? 'Lie in wait: they strike nobody until one of them is struck. Press: they fight as ever.' : 'Lie in wait: they strike nobody until one of them is struck. They are not hidden.', 'z', wait);
        if (men.length > 1) {
          order('pace', '', 'together', 'Together', rush ? 'Together is off: each goes at his own speed, and the fast arrive first. Press: they march together.' : 'Together is on: all march at the pace of the slowest. Press: each goes at his own speed.', 'm', !rush);
          const now = men.every((u) => formOf(u) === formOf(men[0])) ? formOf(men[0]) : undefined;
          order('form', '', 'f_free', 'Free', 'No formation: they go as a crowd and stand in plain rows.', 'n', now === null);
          for (const [k, f] of Object.entries(FORMS)) order('form', k, 'f_' + k, f.plain, `${f.name}, the ${f.plain.toLowerCase()}. ${f.hint} They keep it on the march.`, f.key, now === k);
          order('front', '', 'front', 'Front', 'Draw the front: press this, then hold the right button and draw a line where they are to stand. That is the place, the breadth and the facing: drawn from left to right they look away from you. Holding Alt while you draw does the same. Without it the right button draws the box that selects.', 'f', !!v.drawFront);
        }
        hint = hint || (v.drawFront ? 'Draw the front: hold the right button and draw the line they are to stand on.' : v.mode === 'inside' ? 'Go inside: click the hall, tower, fort or house. Press the button again for the nearest.' : v.mode === 'guard' ? 'Guard: click one of your own people, a building or a place.' : v.mode === 'patrol' ? 'Patrol: click where they are to go and come back from.' : v.amove ? 'Attack-move: choose where to march.' : (matchMedia('(pointer: coarse)').matches ? 'Soldiers: tap where to march, or an enemy to attack.' : 'Soldiers: right-click where to march, or on an enemy to attack.') + (men.length < units.length && !mixed ? ' To build, choose villagers alone.' : ''));
      }
      if (units.some((u) => u.def.boat && u.guests && u.guests.length)) btn('out', '', ico('out'), 'Go ashore', 'The men on board step onto the bank. Or send the boat to a place on land.', 'plate on');
      if ((!narrow || !M.front) && !shelter() && roomy && units.every((u) => u.type === 'villager')) btns.push(EMPTY); // its place is kept, so that Stop and Delete never move
      btn('stop', '', ico('stop'), 'Stop', 'Stop what they are doing (X)', 'plate');
      btn('delete', '', ico('dismiss'), 'Delete', 'Give up the chosen people: they fall where they stand and do not come back. You are asked first. (Delete)', 'plate danger');
      if (menu && !roomy) this.lettered = null;
    } else if (mine && first.kind === 'building') {
      if (first.built && first.def.trains) {
        const can = g.trains(first), later = g.shut(first).filter((t) => soon(UNITS[t])), rank = first.def.trains;
        for (const t of later.length ? [...can, ...later].sort((a, b) => ageOf(UNITS[a]) - ageOf(UNITS[b]) || rank.indexOf(a) - rank.indexOf(b)) : can) {
          const d = UNITS[t], shut = later.includes(t) ? soon(d) : '';
          btn('train', t, pic('unit', t), d.name, `${d.name} (${costText(d.cost)}). ${shut ? `Needs the ${shut}. ` : ''}${d.desc}`, shut ? 'poor shut' : g.canAfford(0, d.cost) ? '' : 'poor', d.cost, shut);
        }
        const next = g.players[0].age + 1, a = next <= g.lastAge && AGES[next];
        if (first.type === 'town' && a && g.advancing(0)) btn('train', 'age' + next, broad('town', next), a.name, `The ${a.name} is on its way.`, 'age poor wide'); // it keeps its place, so that no other button moves under the pointer
        else if (first.type === 'town' && a) {
          const ready = g.readyToAdvance(0);
          btn('train', 'age' + next, broad('town', next), a.name, `Enter the ${a.name} (${costText(a.cost)}). ${ready ? (g.mission && a.then) || a.desc : g.lacksFor(0) + '.'}`, !ready ? 'age poor shut' : g.canAfford(0, a.cost) ? 'age' : 'age poor', a.cost, ready ? '' : g.lacksShort(0));
        }
        this.improvements(g, first, btns);
        const trains = g.trains(first).length > 0; // the tents of an army and the halls of some battles train nobody: no gathering point there
        if (trains) hint = first.def.wharf ? 'Point at the water to set where new boats go: a shoal, and they fish there.' : (matchMedia('(pointer: coarse)').matches ? 'Point at the map to set where new units gather.' : 'Right-click the map to set where new units gather.');
        this.queue(first, sel, btns, vals);
        if (first.popBlocked && first.queue.length && sel.length === 1) hint = roomText(g);
        if (trains) btn('gather', '', ico('gather'), 'Gather point', 'Point at the map to set where new units gather.', 'plate' + (v.gather ? ' on' : ''));
      }
      if (first.built && !first.def.trains && !first.def.sacred) { this.improvements(g, first, btns); this.queue(first, sel, btns, vals); }
      if (first.built && first.def.studies) hint = 'Choose what the scholars study. Many studies can run side by side.';
      if (g.shelters(first)) {
        if (sel.some((b) => b.guests && b.guests.length) || (first.type === 'town' && g.rung(0))) btn('out', '', ico('out'), 'Come out', first.type === 'town' ? 'Everybody comes out and goes back to work' : 'Everybody inside comes out', 'plate on');
        else if (first.type === 'town') btn('bell', '', ico('bell'), 'Ring bell', 'All villagers hurry into the nearest hall, tower or house.', 'plate');
      }
      if (first.built && first.def.trades) { // above what can be sold, below what can be bought; on a low screen side by side
        const p = g.players[0], low = innerHeight < 521, say = (way) => `<div class="deal">${way === 'sell' ? 'Sell' : 'Buy'}<b>${LOT}</b></div>`;
        const one = (way, r) => {
          const n = priceOf(p, way, r), can = way === 'sell' ? p.res[r] >= LOT : p.market.purse >= n, name = RES_LABEL[r].toLowerCase(); vals[way + r] = n;
          btns.push(`<button class="cmd plate trade${can ? '' : ' poor'}" type="button" data-act="${way}" data-arg="${r}" data-hint="${can ? '' : way === 'sell' ? `You have less than ${LOT} ${name}. ` : 'Not enough panas: sell something first. '}${way === 'sell' ? `Sell ${LOT} ${name} for the panas shown. Each sale makes ${name} cheaper for a while.` : `Buy ${LOT} ${name} for the panas shown. Each purchase makes ${name} dearer for a while.`}" aria-label="${way === 'sell' ? 'Sell' : 'Buy'} ${LOT} ${name}">${ico(r)}<span data-v="${way + r}"></span></button>`);
        };
        if (low) for (const way of ['sell', 'buy']) { btns.push(say(way)); for (const r of RES) one(way, r); }
        else { btns.push(say('sell'), say('buy')); for (const r of RES) { one('sell', r); one('buy', r); } }
        vals.purse = p.market.purse;
        btns.push(`<div class="deal purse"><img src="${kept('assets/ui/i_pana.png')}" alt="">Panas<b data-v="purse"></b></div>`);
        for (const t of g.trains(first)) { const d = UNITS[t]; btn('train', t, pic('unit', t), d.name, `${d.name} (${costText(d.cost)}). ${d.desc}`, g.canAfford(0, d.cost) ? '' : 'poor', d.cost); }
        hint = `Sell goods for panas, silver coins, and buy other goods with them. The dealers keep ${feeOf(p)} in a hundred.`;
      }
      if (first.built && first.def.door && !first.ajar) { const on = first.locked; btn('lock', on ? '0' : '1', ico(on ? 'gateopen' : 'gateshut'), on ? 'Open gate' : 'Close gate', on ? 'The gate opens again for your own people' : 'The gate stays shut: nobody goes in or out, not even your own people', 'plate' + (on ? ' on' : '')); }
      if (!first.built) btn('delete', '', ico('cancel'), 'Cancel', 'Stop building it. The cost of the part not yet built comes back. (Delete)', 'plate danger');
      else if (!first.def.sacred) btn('delete', '', ico('demolish'), 'Demolish', 'Tear down this building (Delete)', 'plate danger raze');
    }
    if (!first && !v.placing) { // nothing selected: the people at a glance, each a way to call them
      const count = {}, jobs = { food: ['Food', 'gathering food'], wood: ['Wood', 'cutting wood'], stone: ['Stone', 'breaking stone'], iron: ['Gold', 'digging gold'], build: ['Building', 'at a building site'], about: ['On the way', 'on the move'] };
      const hp = {}, full = {}, slots = this.slots || (this.slots = new Set());
      for (const e of g.ents) { const f = this.folk(e); if (f) { count[f] = (count[f] || 0) + 1; hp[f] = (hp[f] || 0) + Math.max(0, e.hp); full[f] = (full[f] || 0) + e.maxHp; slots.add(f); } }
      // Every kind keeps its place for the whole match, in one fixed order. A kind of which nobody is left stays where it was, dark, so that no other button moves under the pointer.
      for (const t of [...(innerHeight < 521 || innerWidth < 561 ? [] : Object.keys(jobs)), ...Object.keys(UNITS)]) { // on a phone only the soldiers; those without work have a button of their own
        if (!slots.has(t) || (jobs[t] && !count[t]) || (roomy && !jobs[t])) continue; // the work of villagers changes all the time: those buttons come and go as before
        const job = jobs[t], n = count[t] || 0, well = n ? Math.round(hp[t] / full[t] * 100) : 0; vals['n' + t] = n; if (!job) vals['h' + t] = well;
        const say = n ? `Select ${job ? 'the villagers ' + job[1] : 'every ' + esc(UNITS[t].name)}` : `No ${esc(UNITS[t].name)} is in the field`;
        btns.push(`<button class="cmd folk${job && t !== 'about' ? ' plate' : ''}${royal(t)}${n ? '' : ' none'}" type="button" data-act="folk" data-arg="${t}" data-hint="${say}" aria-label="${say}">` +
          (job && t !== 'about' ? ico(t) : pic('unit', job ? 'villager' : t)) + (job ? '' : armTag(t) + `<div class="hp ${well < 30 ? 'low' : well < 60 ? 'mid' : ''}"><i data-v="h${t}"></i></div>`) + `<span>${job ? job[0] : esc(brief(UNITS[t].name))}<b data-v="n${t}"></b></span></button>`);
      }
    }
    if (hint !== this.said) { this.said = hint; const full = first && first.popBlocked; this.defaultHint = hint = full || this.fresh(hint, v.placing) ? hint : ''; this.tell(hint, null, v.placing || full ? 0 : 4500); this.el.hint.classList.toggle('warn-text', !!(first && first.popBlocked)); }
    this.setHtml(this.el.cmds, btns.join(''), vals); this.fitNames(this.el.cmds); this.aside();
    this.studies(g, mine && first.kind === 'building' && first.def.studies && first.built && sel.length === 1 && !v.placing ? first : null);

    // ---- selection info
    let html = '';
    const now = {};
    const soldiers = roomy && !first && g.ents.some((e) => { const f = this.folk(e); return f && e.type !== 'villager'; }) || this.kindSlots?.size > 1;
    if (roomy && ((!first && !v.placing && soldiers) || (first && first.kind === 'unit' && first.owner === 0 && !sel.some((e) => e.single) && (sel.length > 1 || this.byKind === String(first.id))))) html = this.kinds(sel, now, pic);
    else if (!first && !v.placing) {
      const men = g.ents.flatMap((e) => (e.owner === 0 && e.guests ? [e, ...e.guests.filter((u) => u.housed === true)] : [e])).filter((e) => this.folk(e)), work = men.filter((e) => e.type === 'villager').length, king = men.find((e) => e.def.hero), a = AGES[age], hall = g.ents.some((e) => e.owner === 0 && e.type === 'town' && !e.dead);
      const many = (n, what) => `${n} ${what}${n === 1 ? '' : 's'}`; now.work = many(work, 'villager'); now.men = many(men.length - work, 'soldier');
      html = `<div class="card realm"><button class="portrait" type="button" data-act="${hall ? 'home' : 'folk'}" data-arg="${king ? king.type : ''}" aria-label="${hall ? 'Go to the Royal Hall' : 'Select the king'}">${hall || !king ? pic('building', 'town') : pic('unit', king.type)}</button>` +
        `<div class="meta"><h3>${esc((g.mission ? g.mission.names : PLAYERS.map((p) => p.name))[0])}</h3><div class="stat">${a.name}</div>${work ? '<div class="stat" data-v="work"></div>' : ''}<div class="stat" data-v="men"></div></div></div>`;
    } else if (!first) {
      html = '';
    } else if (sel.length > 1 || (first.single && first.owner === 0 && first.kind === 'unit')) {
      // men whom a battle wants sent one by one (e.single: the trumpeters of Sixty Men) have a picture each, numbered, also those who are not chosen now: so one goes from one to the next
      const by = {}, lone = sel.some((e) => e.single && e.owner === 0) ? g.ents.filter((e) => e.kind === 'unit' && e.single && e.owner === 0 && !e.dead).sort((a, b) => a.id - b.id) : [];
      for (const e of sel) if (!lone.includes(e)) by[e.type] = (by[e.type] || 0) + 1;
      html = `<div class="group">` + lone.map((e, k) =>
        `<button class="chip one${sel.includes(e) ? ' on' : ''}" type="button" data-act="one" data-arg="${e.id}" title="${esc(e.def.name)} ${k + 1}: choose only this one. With Shift: this one too">${pic('unit', faceOf(e))}<b>${k + 1}</b></button>`).join('') + Object.entries(by).map(([t, n]) =>
        `<button class="chip${royal(t)}" type="button" data-act="only" data-arg="${t}" title="Keep only ${esc(UNITS[t]?.name || (BUILDINGS[t] ? nameOf(t, age) : t))}. With Shift: leave them out">${pic(first.kind, t)}${first.kind === 'unit' ? armTag(t) : ''}<b>${n}</b></button>`).join('') +
        `</div><p class="muted">${sel.length} selected</p>`;
    } else {
      const e = first, d = e.def;
      const owner = e.owner >= 0 ? (g.mission ? g.mission.names : PLAYERS.map((p) => p.name))[e.owner] : '';
      const stat = (k, text) => { now[k] = text; return `<div class="stat ${k}" data-v="${k}"></div>`; };
      const num = (label, n, sign = '') => `<span class="num">${label} <b>${typeof n === 'number' ? Math.round(n * 10) / 10 : n}</b>${sign}</span>`;
      const tree = e.type === 'tree' ? this.app.sprites.treeKind(e) : -1, bld = e.kind === 'building', its = bld ? (!e.plain && e.style) || g.players[e.owner]?.age || 1 : 1;
      html = `<div class="card"><div class="portrait">${d.wet ? ico('shoal') : pic(e.kind, bld ? kindOf(e) : e.kind !== 'unit' ? e.type : faceOf(e), tree >= 0 ? tree : Math.max(0, e.owner) + (e.style ? ':' + e.style : ''))}</div><div class="meta"><h3>${esc(bld ? (royalTent(e) ? 'Royal Tent' : nameOf(e.type, its)) : TREE_NAMES[tree] || d.name)}</h3>`;
      const foe = e.owner > 0 && (e.kind === 'unit' || bld); // whose he is and his health share a line, so that his description has as much room as that of our own
      if (owner) html += foe ? `<div class="side"><div class="owner p${e.owner}">${owner}</div>${stat('health', `${Math.min(Math.ceil(e.hp), e.maxHp)} / ${e.maxHp}`)}</div>` : `<div class="owner p${e.owner}">${owner}</div>`;
      if (d.inn) html += stat('extra', e.keeper === 0 ? 'Your men hold it' : e.keeper > 0 ? `Held by ${g.players[e.keeper].realm}` : 'Belongs to nobody');
      else if (e.kind === 'beast') html += stat('left', `${Math.ceil(e.amount)} food${e.body ? ' left' : ''}`) + stat('extra', e.body ? 'Spoils slowly' : d.family === 'deer' ? 'Wild' : e.of === 0 ? 'Yours' : e.of > 0 ? `Follows ${PLAYERS[e.of].name}` : 'Stray');
      else if (e.kind === 'node') html += stat('left', `${Math.ceil(e.amount)} ${(RES_LABEL[e.res] || e.res).toLowerCase()} left`);
      else {
        const more = bld && e.owner === 0 ? g.aid(e) - (e.quit === undefined ? 0 : volleyOf(e.type, its)) : 0; // a burning tower has been left by its own archers
        now.hp = Math.round(Math.max(0, (e.hp / e.maxHp) * 100));
        html += `<div class="hp ${now.hp < 30 ? 'low' : now.hp < 60 ? 'mid' : ''}"><i data-v="hp"></i></div>` ; // armour of a building that strikes nobody, and who is inside, stand beside its health: a line less, so that its description has room
        const digits = `${Math.min(Math.ceil(e.hp), e.maxHp)} / ${e.maxHp}`, inside = e.owner === 0 && d.room && g.shelters(e) ? num('Inside', `${e.guests ? e.guests.length : 0}/${d.room}`) : '', beside = foe ? '' : inside || (bld && !d.atk && d.armor && !d.sacred ? num('Armour', armorOf(e.type, its)) : '');
        if (beside) now.health = digits;
        if (!foe) html += beside ? `<div class="side nums"><div class="stat health"><span data-v="health"></span><span class="word"> health</span></div>${beside}</div>` : stat('health', digits + ' health');
        const hill = bld ? null : sign(g, e), arrows = (at) => (hill && hill.at === at ? `<img class="hill${hill.up ? '' : ' down'}" src="${kept('assets/ui/i_rush.png')}" alt="" title="${hill.why}">` : ''); // higher ground (js/highground.js)
        if (!d.sacred && (d.atk || d.armor && (inside || !beside))) html += `<div class="nums">` + (d.atk && (!bld || g.bows(e)) ? num('Attack', bld && volleyOf(e.type, its) + more > 1 ? `${Math.round(d.atk)}\u00d7${volleyOf(e.type, its) + more}` : Math.round(d.atk), arrows('atk')) : '') + num('Armour', bld ? armorOf(e.type, its) : Math.round(d.armor || 0) + plate(g.players[e.owner], d), arrows('armor')) + (d.range > 1 ? num('Range', bld ? reachOf(e.type, its) + slits(g.players[e.owner], e.type) : g.shortest(e) ? `${g.shortest(e)} to ${range(g.players[e.owner], d)}` : range(g.players[e.owner], d)) : '') + `</div>`;
        if (e.kind === 'unit') {
          if (hill) html += stat('extra', hill.says);
          if (d.caravan) { if (e.owner === 0) html += stat('extra', !e.order ? 'Waits: send it to a market or a rest house' : e.order.load ? `Brings ${e.order.load} gold home` : `Has brought ${e.brought || 0} gold`); } else if (e.carry && e.carry.n >= 1) html += stat('extra', `Carrying ${Math.round(e.carry.n)} ${resWord(e.carry.res)}`);
        } else if (!e.built) { const n = e.owner === 0 ? g.workers(e) : 0; html += stat('extra', n ? `Built in ${clock(g.timeLeft(e, n))}, ${n} worker${n === 1 ? '' : 's'}` : e.owner === 0 ? `${Math.floor(e.progress * 100)}% built. No worker.` : `Being built: ${Math.floor(e.progress * 100)}%`); }
        else if (e.owner === 0 && e.hp < e.maxHp && g.workers(e)) { const n = g.workers(e); html += stat('extra', `Mended in ${clock(g.timeLeft(e, n))}, ${n} worker${n === 1 ? '' : 's'}`); }
        else if ((d.sacred || d.door) && d.brief) ; // its description says it
        else if (d.sacred) html += stat('extra', 'Keep enemies away. It cannot be harmed.');
        else if (d.door) html += stat('extra', e.owner === 0 ? (e.locked ? 'Kept shut' : 'Opens for your people') : 'Break it to get in');
        else if (foe) ; // his stores are his own business: room for the description
        else if (e.type === 'farm') html += stat('extra', `${Math.ceil(e.amount)} food left`);
        else if (d.trades && e.owner === 0) html += stat('extra', `Purse: ${g.players[0].market.purse} panas`);
        else if (d.pop && (e.type !== 'town' || !g.mission)) html += stat('extra', `Room for ${g.houses(e)} people`);
      }
      const shut = d.door && e.owner > 0 ? 'Break it to get in.' : ''; // an enemy's gate opens for nobody of ours
      if (d.desc && (e.owner >= 0 || e.kind === 'beast' || d.inn)) html += `<p class="desc" title="${esc(shut || d.desc)}">${esc(shut || (e.locked ? 'Kept shut. Nobody goes in or out until you open it.' : d.brief) || d.desc)}</p>`;
      html += `</div></div>`;
    }
    this.setHtml(this.el.info, html, now); this.fitNames(this.el.info);
    const name = this.el.info.querySelector('h3'); // a long name is written smaller, never cut off
    if (name && !name.fit) { name.fit = true; const room = name.clientWidth, need = name.scrollWidth; if (need > room && room) name.style.fontSize = Math.floor(parseFloat(getComputedStyle(name).fontSize) * room / need) + 'px'; }
    const side = this.el.info.querySelector('.side .owner'); if (side && !side.fit) { side.fit = true; for (let px = 13; px > 10 && side.scrollWidth > side.clientWidth; px--) side.style.fontSize = px + 'px'; }
    this.fitDesc(this.el.info.querySelector('.desc'));
    for (const n of this.el.info.querySelectorAll('.meta > .nums:not(.side)')) { // on a phone the figures stand in one line beside who is inside: a line too long for the tablet is written shorter and smaller, never cut off
      if (n.fit || !n.lastChild || getComputedStyle(n).flexWrap !== 'nowrap') continue; n.fit = true; const box = n.closest('.card'), over = () => n.lastChild.getBoundingClientRect().right > box.getBoundingClientRect().right - 2; if (!over()) continue;
      n.classList.add('least'); if (over()) for (const q of n.children) q.firstChild.data = q.firstChild.data.replace('Attack', 'Att.').replace('Armour', 'Arm.'); for (let px = 12; px > 9 && over(); px -= 0.5) n.style.fontSize = px + 'px';
    }
  }
  // The description under the numbers is never cut through a line. All of it if there is room, else a little smaller, else as many whole sentences as fit, and only a long first sentence ends with dots. The tooltip has it all.
  fitDesc(p) {
    if (!p || p.fit || !p.offsetParent) return; p.fit = true;
    const box = p.parentNode; box.title = p.title; p.removeAttribute('title'); const nums = box.querySelector('.nums:not(.side)'), z = this.app.scale || 1, edge = box.getBoundingClientRect().bottom / z - parseFloat(getComputedStyle(box).borderBottomWidth); // lengths of the page are those of the enlarged bar divided by its scale
    if (nums && nums.lastChild.offsetTop > nums.firstChild.offsetTop) { nums.classList.add('tight'); if (nums.scrollWidth > nums.clientWidth) nums.classList.add('least'); if (nums.scrollWidth > nums.clientWidth) for (const n of nums.children) n.firstChild.data = n.firstChild.data.replace('Attack', 'Att.').replace('Armour', 'Arm.'); for (let px = 11; px > 10 && nums.scrollWidth > nums.clientWidth; px -= 0.5) nums.style.fontSize = px + 'px'; }
    const by = box.querySelector('.side.nums'), word = by && by.querySelector('.word'); if (word && by.scrollWidth > by.clientWidth) { word.remove(); if (by.scrollWidth > by.clientWidth) by.classList.add('least'); } // the bar above says what the figures are // two rows of numbers become one
    const room = edge - p.getBoundingClientRect().top / z, all = p.textContent, parts = all.match(/.+?[.!?](?=\s|$)\s*|.+$/g) || [all];
    const fits = (px, line, close = 0) => { const n = Math.floor((room + 1) / line); p.style.fontSize = px + 'px'; p.style.letterSpacing = close ? -close + 'px' : ''; p.style.marginRight = close ? '-6px' : ''; p.style.lineHeight = line + 'px'; p.style.webkitLineClamp = 'none'; if (p.offsetHeight <= n * line) return true; p.style.webkitLineClamp = Math.max(1, n); return false; };
    for (let k = parts.length; k > 0; k--) { p.textContent = parts.slice(0, k).join('').trim(); if (fits(13, 15) || fits(13, 15, 0.25) || fits(12.5, 15, 0.25) || fits(12, 14) || fits(12, 14, 0.25) || (k === 1 || k === parts.length) && fits(11.5, 14, 0.25)) return; }
    p.textContent = all; fits(12, 14); if (room < 13) p.style.display = 'none';
  }
}

// ---------------------------------------------------------------- the places to save
// What a saved game is, in plain words. s: look() of js/save.js
export const titleOf = (s) => (s.mission ? find(s.mission)?.chapter.title || (s.mission === 'firststeps' ? 'First steps' : 'A battle') : s.place === 'own' ? 'Own map' : (LINES[(s.place || '').replace('~', '')] || LINES.ganges).split(':')[0]);
const OWN = Object.fromEntries(AUTOS.map((slot) => [slot, slot === 'auto' ? 'Last game' : 'Kept'])); // written by the game itself
const played = (t) => { const m = Math.floor(t / 60), h = Math.floor(m / 60), many = (n, what) => `${n} ${what}${n === 1 ? '' : 's'}`; return m < 1 ? 'just begun' : [h && many(h, 'hour'), m % 60 && many(m % 60, 'minute')].filter(Boolean).join(' ') + ' played'; };
const dayOf = (at) => {
  const d = new Date(at), now = new Date(), clock = String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0'), eve = new Date(now); eve.setDate(now.getDate() - 1);
  const day = d.toDateString() === now.toDateString() ? 'today' : d.toDateString() === eve.toDateString() ? 'yesterday' : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', ...(d.getFullYear() === now.getFullYear() ? {} : { year: 'numeric' }) });
  return `${day}, ${clock}`;
};
// The list in the pause menu, and on the first screen behind "Continue" when there are several. freeze: gives the text of the match; open: begins a saved one; close: back to where one was.
export function savesPanel(app, { freeze, open, close }) {
  const box = $('menu-saves'), list = box.querySelector('.tale'), note = box.querySelector('.note'), b = Object.fromEntries(['keep', 'open', 'drop', 'yes', 'no'].map((k) => [k, $('saves-' + k)]));
  let at = 'auto', ask = null, last = null; // the place that is chosen; the question that is open; where this match was saved last
  const label = (slot) => OWN[slot] || 'Place ' + (PLACES.indexOf(slot) + 1);
  const usual = () => (app.game ? 'Choose a place, then save or open.' : SLOTS.map(look).some((s) => s && s.fits) || !SLOTS.some(look) ? 'Choose a saved game, then open it.' : outdated() === 'broken' ? 'The saved game is damaged and cannot be opened. Please begin a new one.' : 'The game has changed since these were saved, so they cannot be opened any more. Please begin a new one.');
  const show = (text) => {
    const top = list.scrollTop, own = AUTOS.map((slot) => [slot, look(slot)]).filter(([slot, s]) => s || slot === 'auto').sort((x, y) => (y[1]?.at || 1e15) - (x[1]?.at || 1e15)), all = [...own, ...PLACES.map((slot) => [slot, look(slot)])], mine = all.find(([slot]) => slot === at)?.[1]; // those the game keeps by itself first, the newest on top
    list.innerHTML = all.map(([slot, s]) => `<button class="battle" type="button" data-slot="${slot}" aria-pressed="${slot === at}"><span><b>${label(slot)}: ${!s ? 'empty' : s.fits ? esc(titleOf(s)) : s.broken ? 'a damaged game' : 'an older game'}</b>` +
      (!s ? (slot === 'auto' ? 'The game saves here by itself every minute' : '') : !s.fits ? (s.broken ? 'It cannot be opened' : 'This version of the game cannot open it') : `${s.mission ? esc(find(s.mission)?.campaign.legend || (s.mission === 'firststeps' ? 'A lesson' : 'Battle')) : 'Single Player'}, ${LEVEL_NAME[s.level] ? LEVEL_NAME[s.level] + ', ' : ''}${(AGES[s.age] || AGES[1]).name}, ${played(s.time)}<em>${dayOf(s.at)}</em>`) + '</span></button>').join('');
    list.scrollTop = top;
    note.textContent = ask ? ask.text : text || usual();
    for (const k of ['keep', 'open', 'drop']) b[k].hidden = !!ask || (k === 'keep' && !app.game);
    b.yes.hidden = b.no.hidden = !ask; if (ask) b.yes.textContent = ask.yes;
    b.keep.disabled = !!OWN[at]; b.open.disabled = !mine || !mine.fits; b.drop.disabled = !mine || (!!OWN[at] && !!app.game && mine.match === app.game.match); // the match that is being played would only be written again
  };
  const question = (text, yes, run) => { ask = { text, yes, run }; show(); b.no.focus({ focusVisible: false }); };
  const keep = () => {
    const why = store(at, freeze()); if (!why) last = { game: app.game, slot: at };
    show(!why ? `Saved in ${label(at).toLowerCase()}.` : why === 'full' ? 'Not saved: there is no room left on this device. Delete a saved game, then try again.' : 'Not saved: this browser does not let games be saved.');
  };
  const go = () => {
    const s = fetchSlot(at); if (!s) { show('This saved game is damaged and cannot be opened.'); return; }
    show('Opening\u2026'); setTimeout(() => open(s), 30); // the word is seen first
  };
  list.addEventListener('click', (e) => { const row = e.target.closest('[data-slot]'); if (!row) return; at = row.dataset.slot; ask = null; show(); list.querySelector(`[data-slot="${at}"]`).focus({ focusVisible: false }); });
  b.keep.addEventListener('click', () => { const s = look(at); s ? question(`${label(at)} is taken${s.fits ? ` by ${titleOf(s)}` : ''}. Save over it?`, 'Save over it', keep) : keep(); });
  b.open.addEventListener('click', () => { app.game ? question('Leave this match and open the saved one? What you have not saved is lost.', 'Open it', go) : go(); });
  b.drop.addEventListener('click', () => { const s = look(at); if (s) question(`Delete ${s.fits ? titleOf(s) : s.broken ? 'the damaged game' : 'the older game'} ${OWN[at] ? '' : `in ${label(at).toLowerCase()} `}for good?`, 'Delete it', () => { forget(at); if (OWN[at]) at = 'auto'; show('Deleted.'); app.stay?.(); }); });
  b.yes.addEventListener('click', () => { const run = ask && ask.run; ask = null; if (run) run(); }); b.no.addEventListener('click', () => { ask = null; show(); });
  $('btn-saves-back').addEventListener('click', close);
  return {
    // on: opened, with a word if there is something to tell. In a match the place it was saved in last is chosen, or the first empty one; on the first screen the newest game.
    show(on, text) {
      const was = !box.hidden; box.hidden = !on; ask = null; if (!on) return;
      if (!was) {
        const all = SLOTS.map(look).filter((s) => s && s.fits).sort((x, y) => y.at - x.at);
        at = app.game ? (last && last.game === app.game ? last.slot : PLACES.find((slot) => !look(slot)) || PLACES[0]) : all.length ? all[0].slot : 'auto';
      }
      show(text); if (!was) list.querySelector('[aria-pressed="true"]').scrollIntoView({ block: 'nearest' });
    },
    say(text) { if (!box.hidden) show(text); },
  };
}
