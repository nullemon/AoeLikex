// What the battles are built from. A battle lays out its armies in setup(g) and is asked once a second, in judge(g), whether anything happens or it is decided.
// Whatever changes during a battle lives in g.task or on the men themselves as plain data, so that it can be saved. A block that has something to remember is given
// a name (key) and keeps it in g.task[key]; two blocks of one battle need two names. Side 0 is always the player, on the Indian side.

import { shape } from '../map.js';
import { UNITS } from '../data.js';

export const O = (shape(72, true).N - 72) / 2; // the fields are laid out on a square of 72 tiles, which lies in the middle of the land: add O to every fixed position

export const put = (g, type, owner, x, y, n = 1, wide = 4) => {
  const out = [];
  for (let k = 0; k < n; k++) {
    const room = UNITS[type].space, step = room > 0.9 ? 2.3 : room > 0.55 ? 1.3 : 1, p = g.map.nearestPassable(Math.floor(x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * step), Math.floor(y + Math.floor(k / wide) * step));
    if (p) out.push(g.addUnit(type, owner, p[0] + 0.5, p[1] + 0.5));
  }
  return out;
};
export const raise = (g, type, owner, x, y) => { // a finished building as near as possible to where it is wanted
  for (let r = 0; r < 7; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) {
    if (Math.max(Math.abs(i), Math.abs(j)) === r && g.canPlace(owner, type, x + i, y + j, true)) return g.addBuilding(type, owner, x + i, y + j, true);
  }
  return null;
};
export const clear = (g, away) => { // open ground where the battle needs it
  for (const e of g.ents) if (e.kind === 'node' && away(e)) g.kill(e);
  g.ents = g.ents.filter((e) => { if (e.dead) g.byId.delete(e.id); return !e.dead; });
};
export const mend = (g) => { // heroes of the player recover when left alone
  for (const u of g.ents) if (u.def.hero && !u.dead && u.owner === 0 && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 8) u.hp = Math.min(u.maxHp, u.hp + 2);
};
export const mine = (g, o, type) => g.ents.filter((e) => !e.dead && e.kind === 'unit' && e.owner === o && (!type || e.type === type));
export const clock = (s) => (s < 0 ? '0:00' : `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`);
export const say = (g, text, bad) => g.events.push({ type: 'say', text, bad });
export const lives = (u) => u && !u.dead && !u.fled;
export const soldiers = (g, o) => mine(g, o).filter((u) => u.type !== 'villager' && !u.fled);
const far = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const note = (g, key, first) => ((g.task ??= {})[key] ??= { t0: g.time, ...first });
const passed = (g, T) => { const d = g.time - (T.at ?? g.time); T.at = g.time; return d; }; // seconds since the block was last asked

// ---------------------------------------------------------------- bringing men
// men: { spearman: 8, alexander: 1 }. force: how strong this difficulty makes them; a hero always comes once.
export const send = (g, men, at, { owner = 1, force = 1, wide = 5 } = {}) => Object.entries(men).flatMap(([type, n]) => {
  const all = put(g, type, owner, at.x, at.y, 1), more = all[0]?.def.hero ? 0 : Math.max(1, Math.round(n * force)) - 1;
  return more > 0 ? all.concat(put(g, type, owner, at.x, at.y + 1, more, wide)) : all;
});
const arrive = (g, w, at) => { if (w.say) say(g, w.say, (w.owner ?? 1) === 1); g.events.push({ type: 'land', x: at.x, y: at.y }); };

// WAVES. list: [{ t: 95, at: {x, y}, men: {...}, say: '...', owner }], in order; t counts from the first time it is asked.
// Gives { next, wait, done, men }: the wave to come, seconds until then, whether all have come, and who came just now.
export function waves(g, key, list, force = 1) {
  const T = note(g, key, { n: 0 }), w = list[T.n], now = g.time - T.t0;
  let men = [];
  if (w && now >= w.t) { T.n++; men = send(g, w.men, w.at, { owner: w.owner, force }); arrive(g, w, w.at); }
  const next = list[T.n] || null;
  return { next, wait: next ? Math.max(0, next.t - now) : 0, done: !next, men };
}

// AMBUSH. The men are nowhere to be seen until the other side comes within r of spot; then they stand up at all the places in from.
// owner 0: your own ambush, into which you draw the enemy. Gives the men once, when it is sprung; g.task[key].sprung stays true.
export function ambush(g, key, { spot, r = 6, from = [spot], men, say: words, owner = 1, force = 1 }) {
  const T = note(g, key, { sprung: false });
  if (T.sprung || !soldiers(g, 1 - owner).some((u) => far(u, spot) < r)) return [];
  T.sprung = true;
  const all = from.flatMap((at) => send(g, men, at, { owner, force }));
  arrive(g, { say: words, owner }, spot);
  return all;
}

// ---------------------------------------------------------------- what the enemy does
// Those without an order go for whatever is nearest: soldiers first, then people, then buildings.
// want: somebody they would rather have than the nearest, as long as he is within so many tiles; for him they even leave the man they are fighting, if he is not at arm's length.
export function hunt(g, units, want = null, within = 16) {
  for (const u of units) {
    if (u.fled || u.dead) continue;
    if (want && !want.dead && far(u, want) < within) {
      const o = u.order;
      if (!o || (o.t === 'attack' && o.id !== want.id && g.byId.get(o.id) && far(u, g.byId.get(o.id)) > 2.2) || o.t === 'amove') g.cmdAttack([u], want);
      continue;
    }
    if (u.order) continue;
    let best = null, bd = 1e9;
    for (const e of g.ents) if (!e.dead && e.owner === 1 - u.owner && e.type !== 'farm' && !e.fled) { const d = far(e, u) + (e.kind === 'unit' ? (e.type === 'villager' ? 5 : 0) : 7); if (d < bd) { bd = d; best = e; } }
    if (best) { if (bd > 14) g.cmdMove([u], best.x, best.y, true); else g.cmdAttack([u], best); }
  }
}
// Garrisons. station() makes the place where men stand their post; guard() brings back whoever is drawn further than reach from it.
export const station = (units) => { for (const u of units) u.post = { x: u.x, y: u.y }; return units; };
export function guard(g, units, reach = 9) {
  for (const u of units) {
    if (!u.post || u.dead || u.fled) continue;
    const d = far(u, u.post);
    if (d > (u.order && u.order.t === 'attack' ? reach : 3) && (!u.order || u.order.t === 'attack')) g.cmdMove([u], u.post.x, u.post.y, !u.order);
  }
}

// The player's own men keep a place too: whoever stands there with nothing to do goes back to it after a chase, and does not chase further than reach. places: [{ x, y, r }]; an order of the player always counts more.
export function keepPlaces(g, units, places, reach = 6) {
  for (const u of units) {
    if (u.def.hero) continue; const o = u.order, back = !!u.kept && !!u.kept.back && !!o && o.t === 'move' && o.x === u.kept.bx && o.y === u.kept.by;
    if (o && !back && (!o.auto || o.resume)) { delete u.kept; continue; }
    if (!u.kept) { if (!o && !u.path) { const p = places.find((q) => far(u, q) < q.r); if (p) u.kept = { x: u.x, y: u.y }; } continue; }
    if (!places.some((q) => far(q, u.kept) < q.r + 1)) { delete u.kept; continue; } // the place itself has moved on
    if (back) continue; if (far(u, u.kept) > (o ? reach : 2.5)) { g.cmdMove([u], u.kept.x, u.kept.y, false); if (u.order) { u.kept.back = 1; u.kept.bx = u.order.x; u.kept.by = u.order.y; } }
  }
}

// Off the field without a count of the dead: they withdrew, ran off or went home.
export const leave = (g, u) => { u.dead = true; g.players[u.owner].pop -= u.def.pop; };

// ---------------------------------------------------------------- goals
// HOLD OUT for secs seconds. With a spot the clock runs only while your men stand within r of it, and the place is lost when the enemy has had it alone for grace seconds.
export function hold(g, key, { secs, spot, r = 7, grace = 20 }) {
  const T = note(g, key, { left: secs, gone: 0 }), dt = passed(g, T), own = !spot || soldiers(g, 0).some((u) => far(u, spot) < r), foe = !!spot && soldiers(g, 1).some((u) => far(u, spot) < r);
  if (own) { T.left = Math.max(0, T.left - dt); T.gone = 0; } else if (foe) T.gone += dt;
  return { left: T.left, held: own, done: T.left <= 0, lost: T.gone >= grace };
}

// BRING SOMEBODY to a place. who: his type. Gives { unit, left, done, lost }: left is the way still to go, in tiles.
export function escort(g, key, { who, to, r = 4 }) {
  const T = note(g, key, { done: false }), unit = mine(g, 0, who).find(lives) || null, left = unit ? Math.max(0, far(unit, to) - r) : 0;
  if (unit && left === 0) T.done = true;
  return { unit, left, done: T.done, lost: !T.done && !unit };
}

// A FORT for setup(). gates: [['n', 9]] is a gate in the side n, e, s or w, its first tile 9 steps from the corner; four tiles wide, shut to the other side. open: a gap instead of a gate.
// North is the side with the smallest y. Lay it out before anything else stands there; the ground is cleared. Gives the same fort for inside() and taken().
export function fort(g, { x0, y0, x1, y1, owner = 1, gates = [], open = false, towers = false }) {
  clear(g, (e) => e.x > x0 - 3 && e.y > y0 - 3 && e.x < x1 + 4 && e.y < y1 + 4);
  const hole = new Set();
  for (const [side, n] of gates) {
    const flat = side === 'n' || side === 's', x = side === 'w' ? x0 : side === 'e' ? x1 : x0 + n, y = side === 'n' ? y0 : side === 's' ? y1 : y0 + n, type = flat ? 'gate_x' : 'gate_y';
    for (let k = 0; k < 4; k++) hole.add(flat ? `${x + k},${y}` : `${x},${y + k}`);
    if (!open && g.canPlace(owner, type, x, y, true)) g.addBuilding(type, owner, x, y, true);
    if (towers) for (const q of [-2, 4]) raise(g, 'tower', owner, flat ? x + q : side === 'w' ? x0 + 2 : x1 - 3, flat ? (side === 'n' ? y0 + 2 : y1 - 3) : y + q);
  }
  const wall = (x, y) => { if (!hole.has(`${x},${y}`) && g.canPlace(owner, 'wall', x, y, true)) g.addBuilding('wall', owner, x, y, true); };
  for (let x = x0; x <= x1; x++) { wall(x, y0); wall(x, y1); }
  for (let y = y0 + 1; y < y1; y++) { wall(x0, y); wall(x1, y); }
  return { x0, y0, x1, y1 };
}
export const inside = (f, u) => u.x > f.x0 + 1 && u.y > f.y0 + 1 && u.x < f.x1 && u.y < f.y1;
// TAKE A FORT: soldiers of side by stand in it for secs seconds and no enemy soldier is left inside. (Or end the battle when its hall falls, as at Kalinga.)
export function taken(g, key, f, { by = 0, secs = 10 } = {}) {
  const T = note(g, key, { held: 0 }), dt = passed(g, T), won = soldiers(g, by).some((u) => inside(f, u)), foes = soldiers(g, 1 - by).filter((u) => inside(f, u)).length;
  T.held = won && !foes ? T.held + dt : 0;
  return { foes, held: T.held, done: T.held >= secs };
}

// RETREAT IN ORDER: whoever of your soldiers comes within r of the way out leaves the field and is safe. need: how many must get away. who: types that must be among them.
export function retreat(g, key, { to, r = 4, need = 1, who = [] }) {
  const T = note(g, key, { safe: 0, names: [] });
  for (const u of soldiers(g, 0)) if (far(u, to) < r) { u.dead = true; g.players[0].pop -= u.def.pop; T.safe++; if (u.def.hero) T.names.push(u.type); }
  const left = soldiers(g, 0), all = who.every((w) => T.names.includes(w));
  return { safe: T.safe, left: left.length, done: T.safe >= need && all, lost: T.safe + left.length < need || who.some((w) => !T.names.includes(w) && !left.some((u) => u.type === w)) };
}

// The hero of the campaign: warns when he is badly hurt. Gives him, or null when he has fallen.
export function hero(g, type, name) {
  const u = mine(g, 0, type).find(lives) || null, weak = !!u && u.hp < u.maxHp * 0.4, T = note(g, 'hero:' + type, { weak: false });
  if (weak && !T.weak) say(g, `${name} is badly wounded. Out of the fight, quickly!`, true);
  T.weak = weak; if (u) u.crown = 1; // the battle is lost with him: left alone he stays near his place (js/game.js, tied)
  return u;
}
// What can lose the battle, in few words, for risks(g) of a battle: the phone shows these under its first task. more: tasks(g) does not say it, so the computer shows it too. bad: near now
export const alive = (name, u) => u && { text: `${name} ${Math.round((u.hp / u.maxHp) * 100)}%`, bad: u.hp < u.maxHp * 0.4 };
export const atLeast = (n, least, more) => ({ text: `Men ${n}, least ${least}`, bad: n < least * 1.4, more });
export const until = (name, t, more) => ({ text: `${name} ${clock(Math.max(0, t))}`, bad: t < 60, more });
export const health = (u) => (u ? ` (${Math.round((u.hp / u.maxHp) * 100)}%)` : '');

// ---------------------------------------------------------------- the sky
// Give the battle night(g) or storm(g), a number from 0 to 1. over() is 1 between two times and fades in and out over soft seconds:
//   night: (g) => 1 for a battle in the dark; night: (g) => over(g, -99, 300) for a dawn after five minutes; storm: (g) => over(g, 120, 400) for a shower.
export const over = (g, from, to, soft = 60) => Math.max(0, Math.min(1, (g.time - from) / soft, (to - g.time) / soft));
