// Saving and loading. A saved game is plain text in the browser's own storage; nothing leaves the device.
import { UNITS, BUILDINGS, NODES, PLAYERS } from './data.js';
import { makeRoom } from './flora.js';
import { Game } from './game.js';
import { AI } from './ai.js';
import { BEASTS } from './herds.js';
import { tally } from './tally.js';
import { FAR } from './bigland.js';

const VERSION = 3, KEY = 'age-of-india-save-';
const DEFS = { unit: UNITS, building: BUILDINGS, node: NODES, beast: BEASTS };

const pack = (flags) => { // a map of yes and no, as text: lengths of the runs
  const out = []; let v = 0, n = 0;
  for (const f of flags) { if ((f ? 1 : 0) === v) n++; else { out.push(n.toString(36)); v = 1 - v; n = 1; } }
  out.push(n.toString(36));
  return out.join(',');
};
const unpack = (text, flags) => {
  let at = 0, v = 0;
  for (const r of text.split(',')) { const n = parseInt(r, 36); flags.fill(v, at, at + n); at += n; v = 1 - v; }
};

// The trees and rocks of the wide country round a battle grow again from the seed: only those that somebody has worked on are kept, and the numbers of those that are gone.
const wild = (e) => e.far && e.kind === 'node' && e.amount === e.def.amount;
const goneOf = (game) => { const n = game.map.nodes.filter((o) => o.far).length, out = []; for (let k = FAR; k < FAR + n; k++) { const e = game.byId.get(k); if (!e || e.dead) out.push(k - FAR); } return out; };
export function freeze(game, ai) {
  const bare = ({ def, sx, sy, z, wx, wy, still, yard, guests, ...rest }) => (guests && guests.length ? { ...rest, guests: guests.map(bare) } : rest), ents = game.ents.filter((e) => !e.dead && !wild(e)).map(bare); // guests: those inside a hall or tower
  return JSON.stringify({
    v: VERSION, court: !!BUILDINGS.town.plan, at: Date.now(), match: (game.match ||= Date.now().toString(36) + Math.random().toString(36).slice(2, 8)), groups: game.groups || {}, seed: game.seed, size: game.map.area, began: game.began, cloth: PLAYERS.map((p) => p.cloth), difficulty: game.difficulty, mission: game.mission ? game.mission.id : null, land: game.map.land.stamp || 0, place: game.map.land.key, task: game.task || null, vyuhas: game.vyuhas,
    time: game.time, damp: game.damp, cleared: game.cleared, gone: goneOf(game), nextId: game.nextId, stats: game.stats, eye: game.eye, tally: game.tally, luck: Math.floor(Math.random() * 1e9), ents, corpses: game.corpses, ruins: game.ruins,
    players: game.players.map((p) => ({ age: p.age, res: p.res, pop: p.pop, popCap: p.popCap, market: p.market, got: p.got, known: p.known, explored: pack(p.explored) })), ai: ai && ai.save(),
  }, (k, v) => (typeof v === 'number' && !Number.isInteger(v) ? short(v) : v));
}

export function thaw(text) {
  const s = JSON.parse(text);
  if (s.v !== VERSION || !!s.court !== !!BUILDINGS.town.plan) throw new Error('made by another version of the game'); // 3: the Royal Hall has a court (court: whether its pictures were there)
  for (const e of s.ents.flatMap((q) => [q, ...(q.guests || [])])) if (!DEFS[e.kind] || !DEFS[e.kind][e.type]) throw new Error('holds something this version does not know: ' + e.type);
  const game = new Game({ seed: s.seed, difficulty: s.difficulty, mission: s.mission, saved: s, size: s.size, age: s.began || 1 });
  if ((s.land || 0) !== (game.map.land.stamp || 0)) throw new Error('its battlefield has been laid out anew since'); // men would stand in the rocks
  game.plantFar(new Set([...(s.gone || []).map((k) => k + FAR), ...s.ents.filter((e) => e.far).map((e) => e.id)]));
  for (const e of s.ents) {
    e.def = DEFS[e.kind][e.type]; e.dead = false; for (const u of e.guests || []) u.def = UNITS[u.type];
    game.ents.push(e); game.byId.set(e.id, e);
    if (e.kind === 'unit' || e.kind === 'beast') continue;
    game.stand(e, true);
  }
  game.cleared = [...(s.cleared || []), ...makeRoom(game.map, (m) => !s.cleared && s.ents.some((e) => e.kind === 'unit' && Math.abs(e.x - m.x) < 1 && Math.abs(e.y - m.y) < 1), s.cleared)].filter((k, n, a) => a.indexOf(k) === n); // an older game knows nothing of the old trees
  for (const k of ['time', 'damp', 'nextId', 'stats', 'corpses', 'ruins']) game[k] = s[k];
  game.task = s.task; if (s.vyuhas) game.vyuhas = s.vyuhas; game.match = matchOf(s); game.groups = s.groups || {}; game.eye = s.eye;
  s.players.forEach((p, n) => { const q = game.players[n]; q.age = p.age || 1; q.res = p.res; q.pop = p.pop; q.popCap = p.popCap; if (p.market) q.market = p.market; if (p.got) q.got = p.got; if (p.known) q.known = p.known; unpack(p.explored, q.explored); });
  game.tally = s.tally || tally(game); // an older saved game: counted from here on
  if (!game.mission) for (const o of [0, 1]) game.recomputePopCap(o); // houses of an older save may have had less room
  game.updateFog();
  let ai = null;
  if (s.ai) { ai = new AI(game, 1); ai.restore(s.ai); }
  return { game, ai, cloth: s.cloth || [0, 1] };
}

// A game kept by hand is packed (LZW): about a tenth of the letters, so that all the places fit into the little a phone allows. Only plain signs go in, and each step
// of the packing gives one letter below the surrogates, which every browser keeps faithfully.
const FIRST = 32, WORDS = 50000;
function squeeze(text) {
  const plain = text.replace(/[^\x00-\x7e]/g, (c) => '\\u' + c.charCodeAt(0).toString(16).padStart(4, '0')), seen = new Map(), out = [];
  let w = plain.charCodeAt(0), n = 128;
  for (let i = 1; i < plain.length; i++) {
    const c = plain.charCodeAt(i), k = w * 128 + c, at = seen.get(k);
    if (at !== undefined) { w = at; continue; }
    out.push(String.fromCharCode(w + FIRST)); if (n < WORDS) seen.set(k, n++); w = c;
  }
  out.push(String.fromCharCode(w + FIRST));
  return out.join('');
}
function unsqueeze(text) {
  const words = Array.from({ length: 128 }, (_, i) => String.fromCharCode(i)), out = [];
  let was = words[text.charCodeAt(0) - FIRST]; out.push(was);
  for (let i = 1; i < text.length; i++) {
    const k = text.charCodeAt(i) - FIRST, now = k < words.length ? words[k] : was + was[0];
    if (words.length < WORDS) words.push(was + now[0]);
    out.push(now); was = now;
  }
  return out.join('');
}

// Slots: 'auto' is written by itself every minute and when the page is left, 'before' is the last game of the match before that one (storeAuto); the five places are for the player. The first is called 'mine' because it was once
// the only one. In 'auto' lies the plain text; in a place first a line that says what it is (headOf), then the packed text. Plain text is read everywhere.
export const PLACES = ['mine', 'two', 'three', 'four', 'five'], SLOTS = ['auto', 'before', ...PLACES];
// Which match a saved game belongs to: every save of one match has the same mark. Older saves have none, there the land and the battle must do.
const matchOf = (s) => s.match || `old ${s.seed} ${s.mission || ''}`;
const headOf = (s) => ({ v: s.v, at: s.at, match: matchOf(s), time: s.time, mission: s.mission || null, place: s.place || null, age: (s.players && s.players[0] && s.players[0].age) || 1 });
// null when it is kept, otherwise why not: 'full' or 'closed' (the browser keeps nothing at all). What was there before stays then.
export function store(slot, text) {
  const packed = () => JSON.stringify(headOf(JSON.parse(text))) + '\n' + squeeze(text);
  for (const make of slot === 'auto' ? [() => text, packed] : [packed]) {
    try { localStorage.setItem(KEY + slot, make()); return null; } catch (e) { /* the packed one may still fit */ }
  }
  try { return localStorage.length ? 'full' : 'closed'; } catch (e) { return 'closed'; }
}
// The save that writes itself. The first one of a new match puts the last game of the other match into 'before', so that the two latest matches are always there.
// A match younger than a minute leaves both alone: looking into a battle for a moment costs nobody his game.
export function storeAuto(game, ai) {
  const was = look('auto'), text = freeze(game, ai);
  if (was && was.match !== game.match) {
    if (game.time < 60 && was.fits) return null;
    try {
      const old = localStorage.getItem(KEY + 'auto');
      try { localStorage.setItem(KEY + 'before', old); } catch (e) { if (was.fits) store('before', old); } // little room: packed
    } catch (e) { /* storage unavailable */ }
  }
  return store('auto', text);
}
// A match that is over is not kept by itself any more; what was saved by hand stays.
export function forgetMatch(game) { for (const slot of ['auto', 'before']) { const s = look(slot); if (s && game.match && s.match === game.match) forget(slot); } }
export function forget(slot) { try { localStorage.removeItem(KEY + slot); } catch (e) { /* storage unavailable */ } }
// A game that could not be opened is put aside, not thrown away: a later version, or one whole again after a half-finished update, may read it.
export function aside(slot) { try { const text = localStorage.getItem(KEY + slot); localStorage.removeItem(KEY + slot); if (text) localStorage.setItem(KEY + 'aside', text); } catch (e) { /* storage unavailable or full */ } }
// What lies in a slot, without the game itself: null when it is empty; fits: this version can open it.
export function look(slot) {
  let text = null; try { text = localStorage.getItem(KEY + slot); } catch (e) { /* storage unavailable */ }
  if (!text) return null;
  try { const cut = text.indexOf('\n'), head = cut < 0 ? headOf(JSON.parse(text)) : JSON.parse(text.slice(0, cut)); return { ...head, slot, fits: head.v === VERSION }; } catch (e) { return { slot, fits: false }; }
}
// The same with the text of the game, for thaw; null when it cannot be read.
export function fetchSlot(slot) {
  const head = look(slot); if (!head || !head.fits) return null;
  try { const text = localStorage.getItem(KEY + slot), cut = text.indexOf('\n'); return { ...head, text: cut < 0 ? text : unsqueeze(text.slice(cut + 1)) }; } catch (e) { return null; }
}
// Is there a game that this version cannot open any more? Then the player is told so.
export function outdated() { return SLOTS.some((slot) => { const s = look(slot); return s && !s.fits; }); }
export function newest() {
  const all = SLOTS.map(look).filter((s) => s && s.fits).sort((a, b) => b.at - a.at), best = all[0] || look('aside');
  return best && best.fits ? fetchSlot(best.slot) : null;
}

// Three digits are enough, but rounding must never carry anybody over into the next tile: 71.9995 stays on tile 71.
function short(v) { const r = Math.round(v * 1000) / 1000, t = Math.floor(v); return Math.floor(r) === t ? r : Math.round((t + 0.999) * 1000) / 1000; }
