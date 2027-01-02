// Saving and loading. A saved game is plain text in the browser's own storage; nothing leaves the device.
import { UNITS, BUILDINGS, NODES, PLAYERS } from './data.js';
import { makeRoom } from './flora.js';
import { Game } from './game.js';
import { rivalsOf } from './ai.js';
import { BEASTS, BOW } from './herds.js';
import { tally } from './tally.js';
import { FAR } from './bigland.js';
import { T_WATER, T_FORD, T_DIRT } from './map.js';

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
// Most of a save are trees and rocks that nobody touches from one save to the next: the text of each is kept, and written anew only when something about it has changed.
let last = {}; // the plain text that was written or read last, a million letters: not taken apart again only to see whose it is
const ENTS = '@ents@', digits = (k, v) => (typeof v === 'number' && !Number.isInteger(v) ? short(v) : v), kept = new WeakMap();
function textOf(e, bare) {
  if (e.kind !== 'node') return JSON.stringify(bare(e), digits);
  const old = kept.get(e); let n = 0, same = !!old; if (same) { for (const k in e) if (e[k] !== old.is[n++] || typeof e[k] === 'object' && k !== 'def') { same = false; break; } if (same && n === old.is.length) return old.text; }
  const text = JSON.stringify(bare(e), digits); kept.set(e, { is: Object.values(e), text }); return text;
}
// A few of these texts beforehand in every picture after a match has begun, so that its first save is as quick as the later ones.
export function warm(game) { const at = game.warmed || 0; if (at >= game.ents.length) return; for (let n = at; n < Math.min(at + 60, game.ents.length); n++) if (game.ents[n].kind === 'node') textOf(game.ents[n], bareOf); game.warmed = at + 60; }
const bareOf = ({ def, sx, sy, z, wx, wy, still, bend, slack, yard, ground, guests, ...rest }) => { const own = (guests || []).filter((u) => typeof u.housed !== 'number'); return own.length ? { ...rest, guests: own.map(bareOf) } : rest; };
// What is in the air: arrows, stones and cannon balls. Whose shot it is stands there by name, not with all its figures.
const shotOf = ({ def, done, ...p }) => { const name = (all) => Object.keys(all).find((k) => all[k] === def), u = name(UNITS), b = !u && name(BUILDINGS); return u || b || def === BOW ? { ...p, of: u ? ['unit', u] : b ? ['building', b] : ['bow'] } : null; };
const shotAgain = ({ of: [kind, type], ...p }) => ({ ...p, def: kind === 'bow' ? BOW : DEFS[kind][type] });
// The holes that shot has torn in walls and gates (js/marks.js): only for the eye. [whose, { place: how large }, in this order, at what strength]. An older game has none.
const scarsOf = (game) => { const out = []; for (const [id, r] of game.scars || []) { const b = game.byId.get(id); if (b && !b.dead && r.order.length) out.push([id, r.at, r.order, r.low, r.n]); } return out.length ? out : undefined; };
const scarsAgain = (list, game) => { const all = new Map(); if (Array.isArray(list)) for (const q of list) { if (!Array.isArray(q)) continue; const [id, at, order, low, n] = q, b = game.byId.get(id); if (b && b.kind === 'building' && at && typeof at === 'object' && Array.isArray(order) && order.length && order.every((k) => at[k] === 0 || at[k] === 1)) all.set(id, { at, order, low: low > 0 ? low : b.hp, n: n > 0 ? n : order.length }); } return all; };
export function freeze(game, ai) {
  const ents = game.ents.filter((e) => !e.dead && !wild(e)).map((e) => textOf(e, bareOf)).join(','); // guests: those inside a hall or tower, but for those who are on the list themselves (js/game.js, stays)
  const [before, after] = JSON.stringify({
    v: VERSION, court: !!BUILDINGS.town.plan, at: Date.now(), match: (game.match ||= Date.now().toString(36) + Math.random().toString(36).slice(2, 8)), groups: game.groups || {}, seed: game.seed, size: game.map.area, began: game.began, cloth: PLAYERS.map((p) => p.cloth), difficulty: game.difficulty, mission: game.mission ? game.mission.id : null, land: game.map.land.stamp || 0, place: game.map.land.key, task: game.task || null, heard: game.heard && Object.fromEntries(Object.entries(game.heard).filter(([, t]) => game.time - t < 40)), vyuhas: game.vyuhas,
    time: game.time, checkT: game.checkT, homeT: game.homeT, damp: game.damp, cleared: game.cleared, dried: game.map.dried, gone: goneOf(game), yards: game.yards, nextId: game.nextId, stats: game.stats, eye: game.eye, tally: game.tally, luck: Math.floor(Math.random() * 1e9), ents: ENTS, corpses: game.corpses, ruins: game.ruins, shots: game.projectiles.map(shotOf).filter(Boolean), grass: game.trod.save(game.time),
    rules: game.rules || undefined, fallen: game.fallen.some(Boolean) ? game.fallen : undefined, again: game.again || undefined, kept: game.kept || undefined, lastFell: game.lastFell, burnt: game.burnt, scars: scarsOf(game), starts: game.again ? game.map.starts : undefined, own: game.map.land.own, bridges: game.map.bridges.length && !game.map.land.own ? game.map.bridges : undefined, // bridges: those of an open match (js/bridges.js); Single Player; own: a map of the player's own (js/ownmap.js)
    players: game.players.map((p) => ({ age: p.age, res: p.res, pop: p.pop, popCap: p.popCap, market: p.market, got: p.got, known: p.known, explored: pack(p.explored) })), ai: ai && ai.save(),
  }, digits).split(`"ents":"${ENTS}"`); // with its key: a map of the player may bear any name, also this mark
  const text = before + '"ents":[' + ents + ']' + after; last = { text, head: headOf(JSON.parse(before + '"ents":[]' + after)) }; return text;
}

// Why a saved game cannot be opened: Older, when the game has changed since; every other fault means that the saved game itself is damaged.
export class Older extends Error {}
export function thaw(text) {
  const s = JSON.parse(text);
  if (s.v !== VERSION || !!s.court !== !!BUILDINGS.town.plan) throw new Older('made by another version of the game'); // 3: the Royal Hall has a court (court: whether its pictures were there)
  for (const e of s.ents.flatMap((q) => [q, ...(q.guests || [])])) if (!DEFS[e.kind] || !DEFS[e.kind][e.type]) throw new Older('holds something this version does not know: ' + e.type);
  const game = new Game({ seed: s.seed, difficulty: s.difficulty, mission: s.mission, saved: s, size: s.size, age: s.began || 1 });
  if ((s.land || 0) !== (game.map.land.stamp || 0)) throw new Older('its battlefield has been laid out anew since'); // men would stand in the rocks
  game.plantFar(new Set([...(s.gone || []).map((k) => k + FAR), ...s.ents.filter((e) => e.far).map((e) => e.id)]));
  if (s.dried) { game.map.dried = s.dried; for (const k of s.dried) game.map.terrain[k] = T_DIRT; } // where a battle has laid firm ground under a wall (js/missions/hammir.js)
  else if (game.mission) for (const e of s.ents) if (e.kind === 'building' && DEFS.building[e.type].line) { const k = game.map.idx(e.tx, e.ty); if (game.map.terrain[k] === T_WATER || game.map.terrain[k] === T_FORD) game.map.terrain[k] = T_DIRT; } // an older game
  for (const e of s.ents) {
    e.def = DEFS[e.kind][e.type]; e.dead = false; for (const u of e.guests || []) u.def = UNITS[u.type];
    game.ents.push(e); game.byId.set(e.id, e);
    if (e.kind === 'unit' || e.kind === 'beast') continue;
    game.stand(e, true);
  }
  for (const u of s.ents) if (typeof u.housed === 'number') { const b = game.byId.get(u.housed); if (b) (b.guests ||= []).push(u); else delete u.housed; }
  if (s.yards) game.yards = s.yards;
  game.cleared = [...(s.cleared || []), ...makeRoom(game.map, (m) => !s.cleared && s.ents.some((e) => e.kind === 'unit' && Math.abs(e.x - m.x) < 1 && Math.abs(e.y - m.y) < 1), s.cleared)].filter((k, n, a) => a.indexOf(k) === n); // an older game knows nothing of the old trees
  for (const k of ['time', 'damp', 'nextId', 'stats', 'corpses', 'ruins']) game[k] = s[k];
  game.projectiles = (s.shots || []).map(shotAgain).filter((p) => p.def); // an older game has none
  if (s.homeT > 0) game.homeT = s.homeT; // the town answers a blow once a second
  if (s.checkT > 0) game.checkT = s.checkT; // the battle decides at the same moments as if it had never been put away
  if (s.fallen) game.fallen = s.fallen; if (s.kept) game.kept = true; if (s.lastFell) game.lastFell = s.lastFell; if (s.burnt) game.burnt = s.burnt; if (s.again) { game.again = s.again; game.map.starts = s.starts; }
  game.task = s.task; if (s.heard) game.heard = s.heard; /* what a battle has said a moment ago is not said again */ if (s.vyuhas) game.vyuhas = s.vyuhas; game.match = matchOf(s); game.groups = s.groups || {}; if (s.grass) game.trod.load(s.grass, s.time); /* an older game has none: its grass stands */ game.eye = s.eye;
  s.players.forEach((p, n) => { const q = game.players[n]; q.age = p.age || 1; q.res = p.res; q.pop = p.pop; q.popCap = p.popCap; if (p.market) q.market = p.market; if (p.got) q.got = p.got; if (p.known) q.known = p.known; unpack(p.explored, q.explored); });
  game.tally = s.tally || tally(game); // an older saved game: counted from here on
  if (!game.mission) for (const p of game.players) game.recomputePopCap(p.id); // houses of an older save may have had less room
  game.updateFog();
  if (s.scars) game.scars = scarsAgain(s.scars, game);
  let ai = null;
  if (s.ai) { ai = rivalsOf(game); ai.restore(s.ai); }
  pen(game).time = game.time; return { game, ai, cloth: s.cloth || [0, 1] };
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

// Slots: 'auto' is written by itself every minute and when the page is left; the others of AUTOS hold the matches that were left before it, one each (storeAuto). The five places are for the player. The first is called 'mine'
// because it was once the only one, and 'before' because it was once the only one behind 'auto'. In 'auto' lies the plain text; elsewhere first a line that says what it is (headOf), then the packed text. Plain text is read everywhere.
// Measured: a battle has 120 to 600 thousand letters plain and 15 to 80 thousand packed, and a browser keeps about 5 million: twelve and the five places fit.
export const AUTOS = ['auto', 'before', 'left3', 'left4', 'left5', 'left6', 'left7', 'left8', 'left9', 'left10', 'left11', 'left12'], PLACES = ['mine', 'two', 'three', 'four', 'five'], SLOTS = [...AUTOS, ...PLACES];
// Which match a saved game belongs to: every save of one match has the same mark. Older saves have none, there the land and the battle must do.
const matchOf = (s) => s.match || `old ${s.seed} ${s.mission || ''}`;
const headOf = (s) => ({ v: s.v, at: s.at, match: matchOf(s), time: s.time, mission: s.mission || null, level: s.difficulty, place: s.place || null, age: (s.players && s.players[0] && s.players[0].age) || 1 });
// null when it is kept, otherwise why not: 'full' or 'closed' (the browser keeps nothing at all). What was there before stays then.
export function store(slot, text) {
  const packed = () => JSON.stringify(headOf(JSON.parse(text))) + '\n' + squeeze(text);
  for (const make of slot === 'auto' ? [() => text, packed] : [packed]) {
    try { localStorage.setItem(KEY + slot, make()); return null; } catch (e) { /* the packed one may still fit */ }
  }
  try { return localStorage.length ? 'full' : 'closed'; } catch (e) { return 'closed'; }
}
// The save that writes itself. Every match that was left keeps its own save, however short it was; the first save of another match moves the last one from 'auto' to a free slot. A battle of a campaign is kept once: when the new
// game of it is a minute old, the earlier one goes. When all slots are taken, or the browser has no room, the oldest goes. Whatever goes is named in `gone`, so that the player can be told.
// Gives { why, gone }. why: null when it is kept, else 'full' or 'closed' as in store; then everything is as it was before. gone: heads of what was let go, with because: 'many', 'full' or 'again'.
const raw = (slot, text) => { try { if (text === undefined) return localStorage.getItem(KEY + slot); if (text === null) localStorage.removeItem(KEY + slot); else localStorage.setItem(KEY + slot, text); return true; } catch (e) { return text === undefined ? null : false; } };
const oldest = (all) => all.reduce((a, b) => ((b.at || 0) < (a.at || 0) ? b : a));
// The same match can stand open in two windows. Each window remembers when it opened the match and when it last wrote it (pens): a save of it that is newer was written by the other one and is never written over.
// A window that only stood open has nothing to add; one that was played on goes on as a match of its own, and both are kept.
const pens = new WeakMap(), pen = (game) => { let p = pens.get(game); if (!p) { const now = Date.now(); pens.set(game, (p = { opened: now, wrote: now, time: -1 })); } return p; };
export function storeAuto(game, ai, text = freeze(game, ai)) { // text: when it was written down a moment ago
  const own = pen(game), all = AUTOS.map(look).filter(Boolean), was = all.find((s) => s.slot === 'auto'), gone = []; let mine = all.find((s) => s.match && s.match === game.match);
  if (mine && mine.at > own.wrote) { if (game.time === own.time) return { why: null, gone }; mine = undefined; game.match = null; text = freeze(game, ai); }
  const kept = () => { own.wrote = Date.now(); own.time = game.time; return { why: null, gone }; };
  const drop = (s, because) => { forget(s.slot); all.splice(all.indexOf(s), 1); gone.push({ ...s, because }); };
  const again = game.mission && game.time >= 60 ? all.filter((s) => s !== mine && s.mission === game.mission.id && !(s.at > own.opened)) : []; // not one that another window is playing now
  if (!again.length && (!was || was === mine) && !store('auto', text)) return kept(); // so it is nearly always
  const before = AUTOS.map((slot) => [slot, raw(slot)]);
  for (const s of again) drop(s, 'again');
  let why = null; const put = (slot, make) => { while ((why = make())) { const rest = all.filter((s) => s !== mine && s.slot !== slot && s.slot !== 'auto'); if (why !== 'full' || !rest.length) return false; drop(oldest(rest), 'full'); } return true; };
  if (was && was !== mine && all.includes(was)) { // the last game of the other match goes to a slot of its own: the one this match had, a free one, or that of the oldest
    if (mine) forget(mine.slot); else if (all.length >= AUTOS.length) drop(oldest(all.filter((s) => s !== was)), 'many');
    const free = AUTOS.find((slot) => slot !== 'auto' && raw(slot) === null), old = raw('auto'); forget('auto');
    if (put(free, () => (was.fits && old[0] === '{' && !old.includes('\n') ? store(free, old) : raw(free, old) ? null : 'full'))) was.slot = free;
  } else if (mine && mine.slot !== 'auto') forget(mine.slot);
  if (!why) put('auto', () => store('auto', text));
  if (why) { for (const [slot] of before) forget(slot); for (const [slot, t] of before) if (t !== null) raw(slot, t); return { why, gone: [] }; }
  return kept();
}
// The game of a battle that was left, for its page: the newest save the game made of it by itself. fits: it can be opened.
export function leftOf(mission) { return AUTOS.map(look).filter((s) => s && s.mission === mission).sort((a, b) => b.fits - a.fits || b.at - a.at)[0] || null; }
// A match that is over is not kept by itself any more; what was saved by hand stays.
export function forgetMatch(game) { for (const slot of AUTOS) { const s = look(slot); if (s && game.match && s.match === game.match && !(s.at > pen(game).wrote)) forget(slot); } }
export function forget(slot) { try { localStorage.removeItem(KEY + slot); } catch (e) { /* storage unavailable */ } }
// A game that could not be opened is put aside, not thrown away: a later version, or one whole again after a half-finished update, may read it.
export function aside(slot) { const text = raw(slot); if (!text || slot === 'aside') return; forget(slot); if (!raw('aside', text)) raw(slot, text); } // no room: it stays where it was
// What lies in a slot, without the game itself: null when it is empty; fits: this version can open it; broken: nobody can, for it is damaged.
export function look(slot) {
  let text = null; try { text = localStorage.getItem(KEY + slot); } catch (e) { /* storage unavailable */ }
  if (!text) return null;
  try { const cut = text.indexOf('\n'), head = text === last.text ? last.head : cut < 0 ? headOf(JSON.parse(text)) : JSON.parse(text.slice(0, cut)); if (cut < 0) last = { text, head }; return { ...head, slot, fits: head.v === VERSION, broken: !(head.v > 0) }; } catch (e) { return { slot, fits: false, broken: true }; }
}
// The same with the text of the game, for thaw; null when it cannot be read.
export function fetchSlot(slot) {
  const head = look(slot); if (!head || !head.fits) return null;
  try { const text = localStorage.getItem(KEY + slot), cut = text.indexOf('\n'); return { ...head, text: cut < 0 ? text : unsqueeze(text.slice(cut + 1)) }; } catch (e) { return null; }
}
// Is there a game that this version cannot open? Then the player is told so, and why: 'older' or 'broken' (damaged), else null.
export function outdated() { const bad = SLOTS.map(look).filter((s) => s && !s.fits); return !bad.length ? null : bad.some((s) => !s.broken) ? 'older' : 'broken'; }
export function newest() {
  const all = SLOTS.map(look).filter((s) => s && s.fits).sort((a, b) => b.at - a.at);
  for (const s of [...all, look('aside')]) { const got = s && s.fits && fetchSlot(s.slot); if (got) return got; } // one that cannot be read does not hide the others
  return null;
}

// Three digits are enough, but rounding must never carry anybody over into the next tile: 71.9995 stays on tile 71.
function short(v) { const r = Math.round(v * 1000) / 1000, t = Math.floor(v); return Math.floor(r) === t ? r : Math.round((t + 0.999) * 1000) / 1000; }
