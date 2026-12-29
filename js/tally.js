// What is counted from the first moment of a match for the page of statistics at its end (js/endpage.js). Plain data in g.tally, kept in saved games.
// A list with one entry for each side, however many there are. No browser code here. What was brought in stands in players[n].got, as before.
//
// came: everybody who ever stood on this side, by kind; trained: those of them who were trained here; lost: who was struck down; sent: whom the player sent away;
// beat: whom this side struck down, by kind; raised, gone, razed: buildings finished, lost to others, destroyed at others; fields and walls have numbers of their own.
// people, men, might: how many lived at each mark of time (every `step` seconds), and how strong the soldiers were together: a fresh Spearman counts as one; most, army, folk: the most people, soldiers and villagers at one time.
// A leader is never among the lost: whoever has a name is wounded and carried away (js/missions/kit.js).

import { UNITS } from './data.js';

const MARKS = 180; // so many points of the curves are kept; when there are more, every second one goes and the step is doubled
const add = (o, k, n = 1) => { o[k] = (o[k] || 0) + n; };
export const sum = (o) => Object.values(o).reduce((a, n) => a + n, 0);
export const soldier = (u) => u.def.cls !== 'villager' && !u.def.unarmed && u.type !== 'supplycart' && !u.def.heals && !u.def.caravan;
const side = (age) => ({ came: {}, trained: {}, lost: {}, sent: 0, beat: {}, raised: {}, gone: {}, razed: {}, fields: 0, walls: 0, learned: [], ages: [[age, 0]], trades: 0, most: 0, army: 0, folk: 0, people: [], men: [], might: [] });
// What one soldier is worth in a fight: how long they stand and how hard they strike, measured by the Spearman; a wounded one is worth less.
const worth = new WeakMap(), raw = (d) => Math.sqrt(Math.max(1, d.hp || 1) * Math.max(0, d.atk || 0) / (d.cooldown || 1));
export const might = (u) => { let w = worth.get(u.def); if (w === undefined) worth.set(u.def, w = raw(u.def) / raw(UNITS.spearman)); return w * Math.max(0, Math.min(1, u.hp / u.maxHp)); };
export const tally = (g) => ({ v: 1, from: g.time || 0, step: 5, next: g.time || 0, sides: g.players.map((p) => side(p.age)) });
const of = (g, n) => (g.tally && g.tally.sides[n]) || null; // nobody's things (-1) are not counted

export const joined = (g, u) => { const s = of(g, u.owner); if (s) add(s.came, u.type); };
export const trained = (g, u) => { const s = of(g, u.owner); if (s) add(s.trained, u.type); };
export const aged = (g, n, age) => { const s = of(g, n); if (s) s.ages.push([age, Math.round(g.time)]); };
export const learned = (g, n, what) => { const s = of(g, n); if (s) s.learned.push([what, Math.round(g.time)]); };
export const traded = (g, n) => { const s = of(g, n); if (s) s.trades++; };
const bare = (b) => !!(b.def.line || b.type === 'wall' || b.def.door || b.def.passive);
export const raised = (g, b) => { const s = of(g, b.owner); if (!s) return; if (b.type === 'farm') s.fields++; else if (bare(b)) s.walls++; else add(s.raised, b.type); };
// Somebody or something of a side is gone. by: the side that did it, or -1 for fire, a mine or a plan of the battle.
export function gone(g, e, by = -1) {
  const s = of(g, e.owner); if (!s) return; const f = by === e.owner ? null : of(g, by);
  if (e.kind === 'unit') { if (e.sent === true) { /* sent away by the player; 1: a soldier of the enemy on his march (js/missions/goon.js) */ s.sent++; return; } if (e.def.hero) return; add(s.lost, e.type); if (f) add(f.beat, e.type); return; }
  if (e.kind !== 'building' || e.sent || e.type === 'farm' || bare(e)) return;
  if (!e.built) return; // a site that was only marked out: it was never raised, so it is not lost
  add(s.gone, e.type); if (f) add(f.razed, e.type);
}
// Once a second, beside the question who has won.
export function count(g, last) {
  const T = g.tally; if (!T) return;
  const men = T.sides.map(() => 0), folk = T.sides.map(() => 0), sum_ = T.sides.map(() => 0), mark = g.time >= T.next || last;
  const see = (u) => { if (u.owner < 0 || u.dead || !T.sides[u.owner]) return; if (soldier(u)) { if (!u.fled) { men[u.owner]++; if (mark) sum_[u.owner] += might(u); } } else if (u.def.cls === 'villager' && !u.def.goods && !u.def.hero) folk[u.owner]++; }; // goods: a palanquin is no villager, and neither is Chanakya
  for (const e of g.active) if (e.kind === 'unit') see(e); else if (e.guests) for (const u of e.guests) if (u.housed === true) see(u); // the others are on the list
  T.sides.forEach((s, n) => { s.army = Math.max(s.army, men[n]); s.folk = Math.max(s.folk, folk[n]); s.most = Math.max(s.most, men[n] + folk[n]); });
  if (!mark) return;
  T.next = g.time + T.step; T.sides.forEach((s, n) => { s.people.push(men[n] + folk[n]); s.men.push(men[n]); (s.might ||= s.men.slice(1).map(() => 0)).push(Math.round(sum_[n] * 10) / 10); });
  if (T.sides[0].people.length > MARKS) { T.step *= 2; for (const s of T.sides) for (const k of ['people', 'men', 'might']) s[k] = s[k].filter((v, i) => i % 2 === 0); }
}
