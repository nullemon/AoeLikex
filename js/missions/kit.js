// What the battles are built from. A battle lays out its armies in setup(g) and is asked once a second, in judge(g), whether anything happens or it is decided.
// Whatever changes during a battle lives in g.task or on the men themselves as plain data, so that it can be saved. A block that has something to remember is given
// a name (key) and keeps it in g.task[key]; two blocks of one battle need two names. Side 0 is always the player, on the Indian side.

import { shape } from '../map.js';
import { UNITS, BUILDINGS } from '../data.js';

export const O = (shape(72, true).N - 72) / 2; // the fields are laid out on a square of 72 tiles, which lies in the middle of the land: add O to every fixed position

export const put = (g, type, owner, x, y, n = 1, wide = 4) => {
  const out = [];
  for (let k = 0; k < n; k++) {
    const room = UNITS[type].space, step = room > 0.9 ? 2.3 : room > 0.55 ? 1.3 : 1, p = g.map.nearestPassable(Math.floor(x + ((k % wide) - (Math.min(n, wide) - 1) / 2) * step), Math.floor(y + Math.floor(k / wide) * step), 12, -1, true);
    if (p) out.push(g.addUnit(type, owner, p[0] + 0.5, p[1] + 0.5));
  }
  return out;
};
export const raise = (g, type, owner, x, y) => { // a finished building as near as possible to where it is wanted
  x = Math.round(x); y = Math.round(y); // between two tiles nothing could be seen in its way, and people would walk through it
  const { size = 1, w = size, h = size } = BUILDINGS[type], on = (i, j) => g.map.onField(i, j) && g.map.onField(i + w - 1, j + h - 1) && g.map.onField(i + w - 1, j) && g.map.onField(i, j + h - 1), field = g.map.core && [-2, 0, 2].some((a) => [-2, 0, 2].some((b) => g.map.onField(x + a, y + b))); // a house of the field stays on the field
  for (let r = 0; r < 7; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) {
    if (Math.max(Math.abs(i), Math.abs(j)) === r && (!field || on(x + i, y + j)) && g.canPlace(owner, type, x + i, y + j, true)) return g.addBuilding(type, owner, x + i, y + j, true);
  }
  return null;
};
export const clear = (g, away) => { // open ground where the battle needs it
  for (const e of g.ents) if (e.kind === 'node' && !e.far && away(e)) g.kill(e); // far: the country round the field stays (js/bigland.js)
  g.ents = g.ents.filter((e) => { if (e.dead) g.byId.delete(e.id); return !e.dead; });
};
export const mend = (g) => { // heroes of the player recover when left alone
  for (const u of g.active) if (u.def.hero && !u.dead && u.owner === 0 && u.hp < u.maxHp && g.time - (u.lastHit || -99) > 8) u.hp = Math.min(u.maxHp, u.hp + 2);
};
export const mine = (g, o, type) => g.active.filter((e) => !e.dead && !e.base && e.kind === 'unit' && e.owner === o && (!type || e.type === type)); // base: the people of the enemy's camp (js/missions/foecamp.js), whom no battle counts
export const clock = (s) => (s < 0 ? '0:00' : `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`);
// Has the player ever given his men an order? Men who fight by themselves do not count (order.auto), nor villagers, nor those whom the battle itself sends about (late). Some battles are not won before.
// A battle that uses this asks it at the top of judge(g), in every step from the beginning: an order that has been carried out is not seen any more.
export const led = (g) => (g.task.led ||= mine(g, 0).some((u) => u.order && u.order.t !== 'enter' && !u.order.auto && !u.order.own && !u.late && !u.fled && u.type !== 'villager') ? 1 : 0);
// at: the place the line speaks of; a click on the message or the space key leads there. A line that was said less than 40 seconds ago is not said again.
export const say = (g, text, bad, at) => { const heard = (g.heard ||= {}); if (g.time - heard[text] < 40) return; heard[text] = g.time; g.events.push({ type: 'say', text, bad, x: at?.x, y: at?.y }); };
export const outside = (u) => !u.housed; // whoever is inside a house (js/game.js, stays) lives and counts, but holds no place, digs nothing and reaches nothing
export const lives = (u) => u && !u.dead && !u.fled;
// A place that has to be held until an hour has come is not held from inside the houses. Asked in every step: false as long as more than two in five sit inside, and for 20 seconds after that, while there is still an enemy who came for the place.
export function manned(g, foes) {
  const T = g.task, men = soldiers(g, 0); if (men.filter((u) => u.housed).length > men.length * 0.4) T.sat = g.time;
  return T.sat === undefined || !foes.length || (g.time > T.sat + 20 && (!T.sitting || foes.length < men.length)); // sitting: they sat there when the hour came; then the enemy must be driven back first
}
export function unmanned(g, what) { if (!(g.time < (g.task.sitting || 0))) { g.task.sitting = g.time + 45; say(g, `The men sit in the houses, and nobody holds ${what}. Bring them out!`, true); } }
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
  if (want && want.housed) want = g.byId.get(want.housed); // gone inside: they go for the house
  for (const u of units) {
    if (u.fled || u.dead) continue;
    if (want && !want.dead && far(u, want) < within) {
      const o = u.order;
      if (!o || (o.t === 'attack' && o.id !== want.id && g.byId.get(o.id) && far(u, g.byId.get(o.id)) > 2.2) || o.t === 'amove') g.cmdAttack([u], want);
      continue;
    }
    if (u.order) continue;
    let best = null, bd = 1e9;
    for (const e of g.ents) if (!e.dead && e.owner === 1 - u.owner && e.type !== 'farm' && !e.fled && !e.housed) { const d = far(e, u) + (e.kind === 'unit' ? (e.type === 'villager' ? 5 : 0) : 7); if (d < bd) { bd = d; best = e; } }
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

// Off the field without a count of the dead: they withdrew, ran off or went home.
const went = (g, u) => { const l = u.owner === 0 && (g.task.leaders || []).find((q) => q.id === u.id); if (l && !l.out) l.away = 1; }; // the page of statistics must not say of somebody who came home that they were carried away
export const leave = (g, u) => { went(g, u); u.dead = true; g.players[u.owner].pop -= u.def.pop; };

// ---------------------------------------------------------------- goals
// HOLD OUT for secs seconds. With a spot the clock runs only while your men stand within r of it, and the place is lost when the enemy has had it alone for grace seconds.
export function hold(g, key, { secs, spot, r = 7, grace = 20 }) {
  const T = note(g, key, { left: secs, gone: 0 }), dt = passed(g, T), near = spot ? soldiers(g, 0).filter((u) => far(u, spot) < r) : [], own = !spot || near.some(outside), foe = !!spot && soldiers(g, 1).some((u) => far(u, spot) < r);
  if (own) { T.left = Math.max(0, T.left - dt); T.gone = 0; } else if (near.length) T.gone = 0; /* they sit in a house there: nothing is won and nothing is lost */ else if (foe) T.gone += dt;
  return { left: T.left, held: own, done: T.left <= 0, lost: T.gone >= grace };
}

// BRING SOMEBODY to a place. who: his type. Gives { unit, left, done, lost }: left is the way still to go, in tiles.
export function escort(g, key, { who, to, r = 4 }) {
  const T = note(g, key, { done: false }), unit = mine(g, 0, who).find(lives) || null, left = unit ? Math.max(0, far(unit, to) - r) : 0;
  if (unit && left === 0 && outside(unit)) T.done = true;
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
  const T = note(g, key, { held: 0 }), dt = passed(g, T), won = soldiers(g, by).some((u) => outside(u) && inside(f, u)), foes = soldiers(g, 1 - by).filter((u) => inside(f, u)).length;
  T.held = won && !foes ? T.held + dt : 0;
  return { foes, held: T.held, done: T.held >= secs };
}

// RETREAT IN ORDER: whoever of your soldiers comes within r of the way out leaves the field and is safe. need: how many must get away. who: types that must be among them.
export function retreat(g, key, { to, r = 4, need = 1, who = [] }) {
  const T = note(g, key, { safe: 0, names: [] });
  for (const u of soldiers(g, 0)) if (outside(u) && far(u, to) < r) { leave(g, u); T.safe++; if (u.def.hero) T.names.push(u.type); }
  const left = soldiers(g, 0), all = who.every((w) => T.names.includes(w));
  return { safe: T.safe, left: left.length, done: T.safe >= need && all, lost: T.safe + left.length < need || who.some((w) => !T.names.includes(w) && !left.some((u) => u.type === w)) };
}

// What a leader has left, 1 to 0: some are led away long before their health is gone (flees), and that is where the battle is lost.
export const strength = (u) => { if (!u) return 0; const low = u.def.flees === true ? 0.25 : u.def.flees || 0; return Math.max(0, (u.hp / u.maxHp - low) / (1 - low)); };
// A wounded leader without an order steps back from whoever is near: a few steps to open ground on the side of their own men, at most WAY from where they stood. An order to attack, to march or to go somewhere is obeyed.
const NEAR = 7, WAY = 13, WORN = 12; // WORN: so many times without one soldier of their own near
// Nobody of their own men is near a wounded leader: he or she goes back to the village without being told, where the houses and the people are.
function goHome(g, u) {
  if (!g.task.village) return false; const h = g.ents.find((e) => e.kind === 'building' && e.owner === 0 && e.type === 'town' && !e.dead && !e.fled); if (!h || far(h, u) < 14 || far(h, u) > 90) return false;
  u.order = { t: 'move', x: h.x, y: h.y + 4.5, auto: true }; u.path = null; u.swing = null; u.stay = { x: h.x, y: h.y + 4.5 }; say(g, `${u.def.name} stands alone and goes back to the village.`, true, u); return true;
}
function stepBack(g, u) {
  const o = u.order; if (u.def.boat || u.swim || u.housed || (o && !o.auto)) { u.ground = null; return; }
  const from = u.ground ||= { x: u.x, y: u.y }, foes = g.active.filter((e) => e.kind === 'unit' && !e.dead && e.owner !== u.owner && e.def.atk > 0 && (!e.fled || e.def.cls === 'gun') && far(e, u) < Math.max(NEAR, e.def.range + 1.5)), least = (p) => foes.reduce((a, e) => Math.min(a, far(e, p)), 14);
  if (!foes.length || (o && o.t === 'move' && least(o) > 5)) return;
  const own = mine(g, 0).filter((e) => e !== u && e.def.cls !== 'villager' && far(e, u) < 22); if (own.some((e) => !e.def.hero)) u.worn = 0; else if (goHome(g, u)) return; else if ((u.worn = (u.worn || 0) + 1) > WORN) return; // nobody is left to fall back on: not for ever round and round
  const mid = own.length ? { x: own.reduce((a, e) => a + e.x, 0) / own.length, y: own.reduce((a, e) => a + e.y, 0) / own.length } : u, worth = (p) => least(p) - far(p, mid) * 0.3;
  let best = null, most = worth(u) + 1; for (const r of [8, 5]) for (let k = 0; k < 16; k++) { const p = { x: u.x + Math.cos(k * Math.PI / 8) * r, y: u.y + Math.sin(k * Math.PI / 8) * r }; if (far(p, from) > WAY || !g.map.passableAt(p.x, p.y) || !g.map.lineClear(u.x, u.y, p.x, p.y)) continue; const w = worth(p); if (w > most) { most = w; best = p; } }
  if (best) { u.order = { t: 'move', x: best.x, y: best.y, auto: true }; u.path = null; u.swing = null; u.stay = { ...best }; }
}
// How a leader is spoken of the second time, without "him" or "her": by their rank, or by name.
const RANKS = ['Maharana', 'Maharaj', 'Rani', 'Samrat', 'Padshah', 'Emperor', 'Peshwa', 'Sultana', 'King', 'Prince'];
export const rankOf = (name) => { const w = name.split(' '), r = RANKS.find((q) => w.includes(q)); return r ? 'the ' + r : name; };
// Notes a leader of the player for the small picture with the bar of life (js/leader.js) and for the last page. u: him or her now, or null.
export function lead(g, type, name, u) {
  const all = (g.task.leaders ||= []), l = all.find((q) => q.type === type) || (all.push({ type, name, id: 0, now: 1 }), all.at(-1));
  l.name = name; if (u) { l.id = u.id; l.now = strength(u); l.low = Math.min(l.low ?? 1, l.now); l.out = 0; } else if (!l.away) { l.now = 0; l.out = 1; } // away: carried off by the plan of the battle, not beaten
  return l;
}
// In a battle with a village a wounded leader is carried home: nothing is lost while the hall stands (js/missions/goon.js).
// Where the army has only a tent and no hall has stood yet in the war for the camps, the tent does as well (refuge in goon.js).
export const housed = (g) => !!g.task.village && g.active.some((e) => e.kind === 'building' && e.owner === 0 && (e.type === 'town' || (!g.task.village.free?.had && /^(camp|tent)/.test(e.type))) && !e.dead && !e.fled);
// Is the battle itself over with this leader? In a raid, and where the last of two brothers falls (Sinhagad: final in its village), also while the hall stands.
export const mortal = (g) => !g.task.village || (!g.task.village.free && (g.mission?.village?.final || []).includes('brothers'));
// The two signs before it is too late, at 60 and at 30 of 100, each with a ring on the ground and the small map. soft: the battle can go on without this leader. Gives true while the leader is wounded.
export function signs(g, type, name, u, soft) {
  const s = strength(u), T = note(g, 'hero:' + type, { weak: false }), weak = !!u && s < (T.weak ? 0.75 : 0.6), bad = weak && s < (T.bad ? 0.45 : 0.3), whom = rankOf(name), steps = u && u.crown && (!u.order || u.order.auto);
  if (bad && !T.bad) { say(g, `${name} is badly wounded! Bring ${whom} out of the fight at once${soft || (housed(g) && !mortal(g)) ? '!' : ', or the battle is lost.'}`, true, u); g.events.push({ type: 'land', x: u.x, y: u.y }); }
  else if (weak && !T.weak) { say(g, steps ? `${name} is wounded and steps back. Send soldiers to help!` : `${name} is wounded. Bring ${whom} out of the fight!`, true, u); g.events.push({ type: 'land', x: u.x, y: u.y }); }
  T.weak = weak; T.bad = bad; lead(g, type, name, u).soft = soft ? 1 : 0; return weak;
}
// The leader of the campaign: the two signs, and wounded, a leader steps back without being told. Gives the leader, or null when the battle has lost them.
export function hero(g, type, name, soft) {
  const u = mine(g, 0, type).find(lives) || null; if (u) u.crown = 1; // left alone the leader stays near one place (js/game.js, tied)
  if (signs(g, type, name, u, soft)) stepBack(g, u); else if (u) { u.ground = null; if (strength(u) < 0.85 && (!u.order || u.order.auto) && !u.housed && !u.def.boat && !u.swim && g.time - (u.lastHit ?? -99) < 5 && !mine(g, 0).some((e) => e !== u && !e.def.hero && e.type !== 'villager' && far(e, u) < 14)) goHome(g, u); } return u;
}
// What can lose the battle, in few words, for risks(g) of a battle: the phone shows these under its first task. more: tasks(g) does not say it, so the computer shows it too. bad: near now
export const alive = (name, u) => u && { text: `${name} ${Math.min(100, Math.ceil((u.def.hero ? strength(u) : u.hp / u.maxHp) * 100))}%`, bad: (u.def.hero ? strength(u) : u.hp / u.maxHp) < 0.6 };
export const atLeast = (n, least, more) => ({ text: `Men left: ${n}. At least ${least} must live`, bad: n < least * 1.4, more });
export const until = (name, t, more) => ({ text: `${name} ${clock(Math.max(0, t))}`, bad: t < 60, more });
export const health = (u) => (u ? ` (${Math.min(100, Math.ceil((u.def.hero ? strength(u) : u.hp / u.maxHp) * 100))}%)` : '');

// ---------------------------------------------------------------- the sky
// Give the battle night(g) or storm(g), a number from 0 to 1. over() is 1 between two times and fades in and out over soft seconds:
//   night: (g) => 1 for a battle in the dark; night: (g) => over(g, -99, 300) for a dawn after five minutes; storm: (g) => over(g, 120, 400) for a shower.
export const over = (g, from, to, soft = 60) => Math.max(0, Math.min(1, (g.time - from) / soft, (to - g.time) / soft));

// A leader among his men: sent forward with the others, he does not ride ahead of them into the enemy, but waits until some are in front of him. And once he is badly hurt he
// stays behind when the whole army is sent forward together; an order for him alone, or to go away from the enemy, is obeyed as always. Not on Hard. Ask it for a leader in judge(), after hero().
export function among(g, u, name) {
  if (!u || u.housed || g.difficulty === 'hard') return; const o = u.order; if (!o || o.auto || (o.t !== 'amove' && o.t !== 'attack')) return;
  const men = soldiers(g, 0).filter((e) => !e.def.hero && far(e, u) < 26); if (men.length < 6) return;
  const goal = (q) => (q.t === 'attack' ? g.byId.get(q.id) : q), to = goal(o); if (!to) return;
  const along = men.filter((e) => { const q = e.order && (e.order.t === 'amove' || e.order.t === 'attack') && goal(e.order); return q && Math.hypot(q.x - to.x, q.y - to.y) < 9; }).length;
  const T = g.task.among ||= {}, K = T[u.type] ||= { t: 0, said: 0, hurt: 0 }, foe = soldiers(g, 1).reduce((b, e) => (!b || far(e, u) < far(b, u) ? e : b), null);
  if (strength(u) < 0.5 && along >= 5) { u.order = null; u.path = null; if (!K.hurt) { K.hurt = 1; say(g, `${name} is hurt and stays behind the others. An order for ${rankOf(name)} alone is still obeyed.`); } return; }
  if (!foe || far(foe, u) > 17 || far(foe, u) < 5 || K.t > 25) { if (!foe || far(foe, u) > 24) K.t = 0; return; } // he waits 25 seconds at the most
  if (men.filter((e) => far(e, foe) < far(u, foe) + 0.5).length >= Math.min(6, men.length * 0.4)) return;
  K.t += 1; u.order = { t: 'wait', left: 1, then: o }; u.path = null; if (!K.said) { K.said = 1; say(g, `${name} waits for the men on foot. Nobody rides in alone.`); }
}
