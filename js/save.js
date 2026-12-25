// Saving and loading. A saved game is plain text in the browser's own storage; nothing leaves the device.
import { UNITS, BUILDINGS, NODES, PLAYERS } from './data.js';
import { Game } from './game.js';
import { AI } from './ai.js';
import { BEASTS } from './herds.js';

const VERSION = 2, KEY = 'age-of-india-save-';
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

export function freeze(game, ai) {
  const bare = ({ def, sx, sy, z, guests, ...rest }) => (guests && guests.length ? { ...rest, guests: guests.map(bare) } : rest), ents = game.ents.filter((e) => !e.dead).map(bare); // guests: those inside a hall or tower
  return JSON.stringify({
    v: VERSION, at: Date.now(), seed: game.seed, size: game.map.area, began: game.began, cloth: PLAYERS.map((p) => p.cloth), difficulty: game.difficulty, mission: game.mission ? game.mission.id : null, land: game.map.land.stamp || 0, place: game.map.land.key, task: game.task || null,
    time: game.time, damp: game.damp, nextId: game.nextId, stats: game.stats, luck: Math.floor(Math.random() * 1e9), ents, corpses: game.corpses, ruins: game.ruins,
    players: game.players.map((p) => ({ age: p.age, res: p.res, pop: p.pop, popCap: p.popCap, market: p.market, got: p.got, explored: pack(p.explored) })), ai: ai && ai.save(),
  }, (k, v) => (typeof v === 'number' && !Number.isInteger(v) ? short(v) : v));
}

export function thaw(text) {
  const s = JSON.parse(text);
  if (s.v !== VERSION) throw new Error('made by another version of the game');
  for (const e of s.ents.flatMap((q) => [q, ...(q.guests || [])])) if (!DEFS[e.kind] || !DEFS[e.kind][e.type]) throw new Error('holds something this version does not know: ' + e.type);
  const game = new Game({ seed: s.seed, difficulty: s.difficulty, mission: s.mission, saved: s, size: s.size, age: s.began || 1 });
  if ((s.land || 0) !== (game.map.land.stamp || 0)) throw new Error('its battlefield has been laid out anew since'); // men would stand in the rocks
  for (const e of s.ents) {
    e.def = DEFS[e.kind][e.type]; e.dead = false; for (const u of e.guests || []) u.def = UNITS[u.type];
    game.ents.push(e); game.byId.set(e.id, e);
    if (e.kind === 'unit' || e.kind === 'beast') continue;
    game.stand(e, true);
  }
  for (const k of ['time', 'damp', 'nextId', 'stats', 'corpses', 'ruins']) game[k] = s[k];
  game.task = s.task;
  s.players.forEach((p, n) => { const q = game.players[n]; q.age = p.age || 1; q.res = p.res; q.pop = p.pop; q.popCap = p.popCap; if (p.market) q.market = p.market; if (p.got) q.got = p.got; unpack(p.explored, q.explored); });
  game.updateFog();
  let ai = null;
  if (s.ai) { ai = new AI(game, 1); ai.restore(s.ai); }
  return { game, ai, cloth: s.cloth || [0, 1] };
}

// slots: 'auto' is written by itself every minute and when the page is left, 'mine' by the Save button
export function store(slot, text) { try { localStorage.setItem(KEY + slot, text); return true; } catch (e) { return false; } }
export function forget(slot) { try { localStorage.removeItem(KEY + slot); } catch (e) { /* storage unavailable */ } }
// A game that could not be opened is put aside, not thrown away: a later version, or one whole again after a half-finished update, may read it.
export function aside(slot) { try { const text = localStorage.getItem(KEY + slot); localStorage.removeItem(KEY + slot); if (text) localStorage.setItem(KEY + 'aside', text); } catch (e) { /* storage unavailable or full */ } }
// Is there a game that this version cannot open any more? Then the player is told so.
export function outdated() {
  for (const slot of ['auto', 'mine']) {
    try { const text = localStorage.getItem(KEY + slot); if (text && JSON.parse(text).v !== VERSION) return true; } catch (e) { return true; }
  }
  return false;
}
export function newest() {
  let best = null;
  for (const slot of ['auto', 'mine', 'aside']) {
    if (slot === 'aside' && best) break;
    try {
      const text = localStorage.getItem(KEY + slot);
      if (!text) continue;
      const s = JSON.parse(text);
      if (s.v === VERSION && (!best || s.at > best.at)) best = { slot, text, at: s.at, time: s.time, mission: s.mission };
    } catch (e) { /* unreadable: as if it were not there */ }
  }
  return best;
}

// Three digits are enough, but rounding must never carry anybody over into the next tile: 71.9995 stays on tile 71.
function short(v) { const r = Math.round(v * 1000) / 1000, t = Math.floor(v); return Math.floor(r) === t ? r : t + 0.999; }
