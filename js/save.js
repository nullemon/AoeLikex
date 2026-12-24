// Saving and loading. A saved game is plain text in the browser's own storage; nothing leaves the device.
import { UNITS, BUILDINGS, NODES } from './data.js';
import { Game } from './game.js';
import { AI } from './ai.js';

const VERSION = 1, KEY = 'age-of-india-save-';
const DEFS = { unit: UNITS, building: BUILDINGS, node: NODES };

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
  const ents = game.ents.filter((e) => !e.dead).map(({ def, sx, sy, ...rest }) => rest);
  return JSON.stringify({
    v: VERSION, at: Date.now(), seed: game.seed, difficulty: game.difficulty, mission: game.mission ? game.mission.id : null, task: game.task || null,
    time: game.time, nextId: game.nextId, stats: game.stats, luck: Math.floor(Math.random() * 1e9), ents, corpses: game.corpses, ruins: game.ruins,
    players: game.players.map((p) => ({ age: p.age, res: p.res, pop: p.pop, popCap: p.popCap, explored: pack(p.explored) })), ai: ai && ai.save(),
  }, (k, v) => (typeof v === 'number' && !Number.isInteger(v) ? Math.round(v * 1000) / 1000 : v));
}

export function thaw(text) {
  const s = JSON.parse(text);
  if (s.v !== VERSION) throw new Error('made by another version of the game');
  const game = new Game({ seed: s.seed, difficulty: s.difficulty, mission: s.mission, saved: s }), map = game.map;
  for (const e of s.ents) {
    e.def = DEFS[e.kind][e.type]; e.dead = false;
    game.ents.push(e); game.byId.set(e.id, e);
    if (e.kind === 'unit') continue;
    if (e.def.walkable) map.setOcc(e.tx, e.ty, e.size, e.id, true); else map.setBlock(e.tx, e.ty, e.size, e.id, true);
  }
  for (const k of ['time', 'nextId', 'stats', 'corpses', 'ruins']) game[k] = s[k];
  game.task = s.task;
  s.players.forEach((p, n) => { const q = game.players[n]; q.age = p.age || 1; q.res = p.res; q.pop = p.pop; q.popCap = p.popCap; unpack(p.explored, q.explored); });
  game.updateFog();
  let ai = null;
  if (s.ai) { ai = new AI(game, 1); ai.restore(s.ai); }
  return { game, ai };
}

// slots: 'auto' is written by itself every minute and when the page is left, 'mine' by the Save button
export function store(slot, text) { try { localStorage.setItem(KEY + slot, text); return true; } catch (e) { return false; } }
export function forget(slot) { try { localStorage.removeItem(KEY + slot); } catch (e) { /* storage unavailable */ } }
export function newest() {
  let best = null;
  for (const slot of ['auto', 'mine']) {
    try {
      const text = localStorage.getItem(KEY + slot);
      if (!text) continue;
      const s = JSON.parse(text);
      if (s.v === VERSION && (!best || s.at > best.at)) best = { slot, text, at: s.at, time: s.time, mission: s.mission };
    } catch (e) { /* unreadable: as if it were not there */ }
  }
  return best;
}
