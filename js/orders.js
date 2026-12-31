// The orders of an army: formations that march as one body, guarding, patrols, lying in wait, and the pace of a march. Rules only: no drawing and no input here.
// js/game.js asks for it at a few places (tick, updateUnit, doAttack, damage, spawn); nothing here does anything until the player has given one of these orders.
//
// What a soldier has been told lastingly lies in u.vyuha: { form, rush, lie, rank }
//   form  the formation he keeps: a key of FORMS, or nothing ("as they stand")
//   rush  1: on a march he goes at his own speed and does not wait for the slow
//   lie   1: he lies in wait and strikes nobody until he or a comrade beside him is struck
//   rank  { x, y, look }: his place in the ranks after the last march; where a leader stands near, he goes back to it after a fight
// A troop on the march is a "body" in game.vyuhas.list: one point that walks the way (x, y, ang), and for each man a place beside and behind it. It is saved with the game.
// Orders of the men: { t: 'form', band } he keeps his place in body `band`; { t: 'guard', id | x, y, a, r } he stays round one of his own or a spot.
// A patrol is the march into battle ('amove') with `round: { pts, i }`.
// Boats and everything else that does not walk on land: every question to the map is asked with via(u), as js/boats.js does, and they move by the game's own walk().
import { range } from './improve.js';
import { lies } from './boats.js';
import { roomy, way } from './bigsiege.js';

// Danda, suchi, shakata, mandala and asamhata are names of battle arrays (vyuha) in the old Indian books on war: staff, needle, cart, ring and loose array.
export const FORMS = {
  line: { name: 'Danda', plain: 'Line', key: 'l', hint: 'A broad front, a few ranks deep: spears and swords in front, elephants in the middle, riders on the wings, archers and guns behind.' },
  column: { name: 'Suchi', plain: 'Column', key: 'c', hint: 'Two or three abreast, one behind the other: for roads, woods and gates.' },
  wedge: { name: 'Shakata', plain: 'Wedge', key: 'v', hint: 'A point in front, broad behind: elephants and riders at the point break into a line.' },
  ring: { name: 'Mandala', plain: 'Ring', key: 'b', hint: 'A ring of soldiers round the leader, the archers and those who cannot fight.' },
  loose: { name: 'Asamhata', plain: 'Loose', key: 'o', hint: 'Far apart from each other: a cannon ball, a rocket or an elephant strikes only one.' },
};

const TAU = Math.PI * 2, EIGHTH = Math.PI / 4;
export const via = (u) => u.owner + 100 * (u.def.boat || 0); // the side as the map wants it: boats ask for water (js/boats.js)
const turn = (a, b) => { let d = (b - a) % TAU; if (d > Math.PI) d -= TAU; else if (d < -Math.PI) d += TAU; return d; };
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const look8 = (ang) => ((Math.round(ang / EIGHTH) % 8) + 8) % 8;
const told = (u) => (u.vyuha ||= {});
export const formOf = (u) => (u.vyuha && u.vyuha.form) || null;
const soldier = (u) => u.def.cls !== 'villager';
// room a man takes in the ranks, as in the rows of js/game.js; a leader has air round him
export const gapOf = (u) => u.def.boat ? 2.8 : Math.max(0.66, u.def.space * 1.56, u.def.space > 0.55 ? u.def.space * 2.3 : 0) * (u.def.hero ? 1.4 : 1);
const longOf = (u) => (u.def.boat ? 7.6 : gapOf(u)); // a boat is long and narrow: so much of the way it needs for itself, with clear water before the bow. All boats get the same room, so that every boat can take every place and none has to cross the fleet
const stretch = (units) => (units.length ? longOf(units[0]) / gapOf(units[0]) : 1); // so many times farther apart one behind the other than side by side
const ROLE = { inf: 'foot', archer: 'shot', cav: 'horse', chariot: 'horse', elephant: 'tusk', villager: 'weak' };
const roleOf = (u) => (u.def.hero ? 'hero' : u.def.unarmed || u.def.heals ? 'weak' : u.def.cls === 'gun' ? (u.def.front ? (u.def.great ? 'ram' : 'tusk') : 'engine') : ROLE[u.def.cls] || 'foot');
const aims = new WeakMap(); // where each man of a body is to be at this moment; never saved, found again in the next step

// ------------------------------------------------------------ the shapes
// Each gives a list of { u, a, b }: a steps to the right of the middle, b steps behind the front.
function parts(units) {
  const p = { foot: [], shot: [], horse: [], tusk: [], ram: [], engine: [], weak: [], hero: [] };
  for (const u of [...units].sort((a, b) => (a.type < b.type ? -1 : a.type > b.type ? 1 : a.id - b.id))) p[roleOf(u)].push(u);
  return p;
}
// Rows of at most `wide`, each in the middle, the first of a row in its middle and the others by turns right and left of him. Returns how deep they are.
function rows(out, list, wide, from, stretch = 1, shift = 0) {
  let k = 0, back = from, n = 0;
  while (k < list.length) {
    const row = []; let w = 0, deep = 0;
    while (k < list.length) { const g = gapOf(list[k]) * stretch; if (row.length && w + g > wide + 0.01) break; row.push(list[k++]); w += g; deep = Math.max(deep, g); }
    row.sort((p, q) => (q.def.hero ? 1 : 0) - (p.def.hero ? 1 : 0)); // a leader in the middle of his row
    let l = 0, r = 0; const off = n++ % 2 ? shift : 0;
    row.forEach((u, i) => { const g = gapOf(u) * stretch; if (!i) { out.push({ u, a: off, b: back + deep / 2 }); l = r = g / 2; } else if (i % 2) { out.push({ u, a: off + r + g / 2, b: back + deep / 2 }); r += g; } else { out.push({ u, a: off - l - g / 2, b: back + deep / 2 }); l += g; } });
    if (row.length > 1 && row.length % 2 === 0) { const s = (l - r) / 2; for (let i = out.length - row.length; i < out.length; i++) out[i].a += s; } // an even row stands in the middle too
    back += deep;
  }
  return back;
}
// A block of `cols` abreast whose inner edge is at `edge`, growing to the side `way`.
function block(out, list, cols, edge, way, from) {
  list.forEach((u, i) => { const g = gapOf(u); out.push({ u, a: edge + way * ((i % cols) + 0.5) * g, b: from + (Math.floor(i / cols) + 0.5) * g }); });
}
const breadth = (units, k) => Math.sqrt(units.reduce((s, u) => s + gapOf(u) ** 2, 0) * k);

function line(units, wide) {
  const p = parts(units), out = [], W = wide || clamp(breadth(units, 5), 3, 24);
  let horse = p.horse, mid = [...p.tusk, ...p.foot];
  if (!mid.length) { mid = horse; horse = []; } // riders alone are their own front
  const hg = horse.length ? gapOf(horse[0]) : 0, ranks = horse.length <= 3 ? 1 : horse.length <= 16 ? 2 : 3, cols = Math.min(Math.ceil(horse.length / 2 / ranks), wide ? Math.max(1, Math.floor(W * 0.22 / hg)) : 99), ww = cols * hg; // on a narrow front the wings stand deeper, and the middle keeps its breadth
  const Wc = Math.max(wide ? 1.5 : 3, W - 2 * ww - (ww ? 0.5 : 0));
  const lead = rows(out, p.ram, Wc, 0); let back = lead; // great rams and chariots in a row of their own before all others
  if (p.tusk.length && mid !== horse) { // the elephants in the middle of the front, the men on foot beside them, as deep as an elephant is long
    const tg = gapOf(p.tusk[0]), n = Math.max(1, Math.min(p.tusk.length, Math.floor(Wc / tg))), first = p.tusk.slice(0, n), tw = n * tg, fg = p.foot.length ? gapOf(p.foot[0]) : 1;
    rows(out, first, Wc, lead);
    const deepN = Math.max(1, Math.floor(tg / fg)), colsF = Math.max(0, Math.floor((Wc - tw) / 2 / fg)), take = Math.min(p.foot.length, colsF * deepN * 2), beside = p.foot.slice(0, take);
    const left = beside.filter((_, i) => i % 2 === 0), right = beside.filter((_, i) => i % 2 === 1);
    const byCol = (l, way) => l.forEach((u, i) => out.push({ u, a: way * (tw / 2 + (Math.floor(i / deepN) + 0.5) * fg), b: lead + ((i % deepN) + 0.5) * fg }));
    byCol(left, -1); byCol(right, 1);
    back = rows(out, [...p.tusk.slice(n), ...p.foot.slice(take)], Wc, lead + tg);
  } else back = rows(out, mid, Wc, lead);
  const front = back;
  if (horse.length) { // the riders on both wings, beside the first ranks
    const l = horse.filter((_, i) => i % 2 === 0), r = horse.filter((_, i) => i % 2 === 1);
    block(out, l, cols, -Wc / 2 - 0.25, -1, lead); block(out, r, cols, Wc / 2 + 0.25, 1, lead);
  }
  back = rows(out, p.hero, Wc, back + (p.hero.length ? 0.15 : 0)); // the leader behind the first ranks
  back = rows(out, p.shot, Wc, back + (back > front ? 0.1 : 0.2));
  back = rows(out, p.engine, Wc, back);
  rows(out, p.weak, Wc, back);
  return out;
}
// One behind the other: `files` abreast, a horse beside a horse, an elephant or a gun alone.
function file(seq, files) {
  const out = []; let back = 0, k = 0;
  while (k < seq.length) {
    const g = gapOf(seq[k]), n = seq[k].def.boat ? files : g > 1.6 ? 1 : g > 1 ? Math.min(2, files) : files, row = [];
    while (k < seq.length && row.length < n && Math.abs(gapOf(seq[k]) - g) < 0.3) row.push(seq[k++]);
    row.forEach((u, i) => out.push({ u, a: (i - (row.length - 1) / 2) * g, b: back + g / 2 }));
    back += g;
  }
  return out;
}
function column(units) {
  const p = parts(units), seq = [...p.foot, ...p.tusk, ...p.ram, ...p.shot, ...p.engine, ...p.weak, ...p.horse];
  seq.splice(Math.min(seq.length, Math.ceil(seq.length / 3)), 0, ...p.hero);
  return file(seq, units.length > 45 ? 3 : 2);
}
function wedge(units) {
  const p = parts(units), seq = [...p.ram, ...p.tusk, ...p.horse, ...p.foot], rest = [...p.shot, ...p.engine, ...p.weak], out = [];
  seq.splice(Math.min(seq.length, Math.max(3, Math.ceil(seq.length / 4))), 0, ...p.hero);
  const all = [...seq, ...rest], K = stretch(units); let k = 0, back = 0;
  while (k < all.length) { // each rank as broad as the wedge is deep so far: a point of one, then two, and so on
    const n = k, w = Math.min(22, Math.max(gapOf(all[k]), (back * K + gapOf(all[k])) * 1.1)); let sum = 0;
    while (k < all.length && (k === n || sum + gapOf(all[k]) <= w + 0.01)) sum += gapOf(all[k++]);
    back = rows(out, all.slice(n, k), 99, back);
  }
  return out;
}
function ring(units) {
  const p = parts(units), out = [], big = p.tusk.length ? Math.max(1, Math.floor(p.horse.length / p.tusk.length)) : 0, outer = big ? p.horse.flatMap((u, i) => (i % big === 0 && i / big < p.tusk.length ? [p.tusk[i / big], u] : [u])) : [...p.horse];
  if (!p.horse.length) outer.push(...p.tusk); else if (p.tusk.length > p.horse.length) outer.push(...p.tusk.slice(p.horse.length)); // the elephants spread among the riders
  const groups = [[...p.weak, ...p.engine, ...p.shot], p.foot, p.ram, outer].filter((l) => l.length);
  let r = 0, last = 0, n = 0;
  if (p.hero.length) { out.push({ u: p.hero[0], a: 0, b: 0 }); last = gapOf(p.hero[0]); groups.unshift(p.hero.slice(1)); }
  else if (groups.length > 1 || units.length < 7) { const u = groups[0].shift(); out.push({ u, a: 0, b: 0 }); last = gapOf(u); }
  for (const all of groups) {
    let k = 0;
    while (k < all.length) { // a ring of its own for each kind; where it is too long for one, a full one first
      const g = Math.max(...all.slice(k).map(gapOf)), rmin = Math.max(r + (last + g) / 2, g * 0.6), room = TAU * rmin, sum = all.slice(k).reduce((t, u) => t + gapOf(u) * 1.04, 0);
      let take = all.length - k; if (sum > room * 1.7) { let w = 0; take = 0; while (w + gapOf(all[k + take]) * 1.04 <= room) w += gapOf(all[k + take++]) * 1.04; take = Math.max(1, take); }
      const men = all.slice(k, k + take), arc = men.reduce((t, u) => t + gapOf(u) * 1.04, 0); r = Math.max(rmin, arc / TAU);
      let at = (n++ % 2) * 0.5 * gapOf(men[0]); const slack = (TAU * r - arc) / men.length;
      for (const u of men) { const w = gapOf(u) * 1.04 + slack, t = (at + w / 2) / r; out.push({ u, a: Math.sin(t) * r, b: -Math.cos(t) * r }); at += w; }
      k += take; last = g;
    }
  }
  return out;
}
function loose(units, wide) {
  const p = parts(units), seq = [...p.ram, ...p.tusk, ...p.foot, ...p.horse, ...p.hero, ...p.shot, ...p.engine, ...p.weak], out = [], S = units[0] && units[0].def.boat ? 1.35 : 2.1;
  rows(out, seq, wide || clamp(breadth(units, 6) * 1.4, 4, 26), 0, S, 0.6);
  return out;
}
const SHAPES = { line, column, wedge, ring, loose };

// The places of a troop in a shape, the middle of the troop at 0, 0: { slots: Map(unit -> [a, b]), half, deep, far }.
export function shape(units, kind, wide) {
  const raw = (SHAPES[kind] || line)(units, kind === 'line' || kind === 'loose' ? wide : 0), slots = new Map();
  let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9;
  const K = stretch(units); if (K > 1) for (const s of raw) s.b *= K;
  for (const s of raw) { a0 = Math.min(a0, s.a); a1 = Math.max(a1, s.a); b0 = Math.min(b0, s.b); b1 = Math.max(b1, s.b); }
  const ma = kind === 'ring' ? 0 : (a0 + a1) / 2, mb = kind === 'ring' ? 0 : (b0 + b1) / 2; let far = 0;
  for (const s of raw) { slots.set(s.u, [s.a - ma, s.b - mb]); far = Math.max(far, Math.hypot(s.a - ma, s.b - mb)); }
  return { slots, half: (a1 - a0) / 2, deep: b1 - b0, far };
}
// Men of one kind change places so that nobody crosses the troop: who stands in front and on the left now gets a place in front and on the left.
function settle(sh, units, x, y, ang) {
  const fx = Math.cos(ang), fy = Math.sin(ang), kinds = new Map();
  for (const u of units) { const k = u.def.boat ? 'boat' : u.type; if (!kinds.has(k)) kinds.set(k, []); kinds.get(k).push(u); }
  for (const men of kinds.values()) {
    if (men.length < 2) continue;
    const places = men.map((u) => sh.slots.get(u)).sort((p, q) => p[1] - q[1] || p[0] - q[0]);
    const at = new Map(men.map((u) => [u, [-(u.x - x) * fy + (u.y - y) * fx, -((u.x - x) * fx + (u.y - y) * fy)]]));
    const byDepth = [...men].sort((p, q) => at.get(p)[1] - at.get(q)[1] || p.id - q.id);
    for (let k = 0; k < places.length;) {
      let n = k + 1; while (n < places.length && Math.abs(places[n][1] - places[k][1]) < 0.3) n++;
      const row = byDepth.slice(k, n).sort((p, q) => at.get(p)[0] - at.get(q)[0] || p.id - q.id);
      places.slice(k, n).sort((p, q) => p[0] - q[0]).forEach((pl, i) => sh.slots.set(row[i], pl));
      k = n;
    }
  }
}
const spot = (x, y, ang, a, b, k = 1) => ({ x: x - Math.cos(ang) * b * k - Math.sin(ang) * a * k, y: y - Math.sin(ang) * b * k + Math.cos(ang) * a * k });
// Where a troop would stand in a shape at a place: Map(unit -> { x, y, look }). A place that is no ground for him is drawn towards the middle.
export function placesAt(g, units, kind, x, y, ang, wide) {
  const out = new Map(); if (!units.length) return out;
  const wet = units.filter((u) => u.def.boat); if (wet.length && wet.length < units.length) { for (const l of [wet, units.filter((u) => !u.def.boat)]) for (const [u, p] of placesAt(g, l, kind, x, y, ang, wide)) out.set(u, p); return out; } // boats and men each among themselves
  const who = via(units[0]), sh = ground(g, who, units, kind, x, y, ang, wide).sh; settle(sh, units, x, y, ang);
  const at = places(g, who, [...sh.slots].map(([u, p]) => [u.id, p, gapOf(u), u]), x, y, ang);
  for (const u of units) { const p = at[u.id]; if (p) out.set(u, { x: p[0], y: p[1], look: p[2] ?? look8(ang) }); }
  return out;
}
// The shape for a place: if fewer than four in five would find ground there, the front is made narrower step by step. tight: even so it does not fit.
function ground(g, who, units, kind, x, y, ang, wide) {
  const first = shape(units, kind, wide); let sh = first; const ok = () => fits(g, who, sh.slots.values(), x, y, ang) >= 0.8;
  if (kind === 'column' || ok()) return { sh, tight: false };
  if (kind === 'line' || kind === 'loose') for (let w = 2 * sh.half * 0.75; w >= 2.5 && !ok(); w *= 0.75) sh = shape(units, kind, Math.max(3, w));
  return ok() ? { sh, tight: false } : { sh: first, tight: true }; // if no front is narrow enough they keep the shape they have: forming a thin file would only cost time
}
function fit(g, u, x, y, ang, a, b, seen) {
  const who = via(u);
  for (const k of [1, 0.85, 0.7, 0.55, 0.4, 0.25, 0.1, 0]) { const p = spot(x, y, ang, a, b, k); if (g.map.passableAt(p.x, p.y, who) && (k === 0 || roomy(g, u, p.x, p.y)) && (k === 0 || !seen || g.map.lineClear(x, y, p.x, p.y, who))) { p.k = k; return p; } }
  return { x, y, k: 0 };
}

// ------------------------------------------------------------ the way of a body
function lay(b, pts) { // pts: from where it is to where it goes
  b.pts = pts; b.len = [0]; for (let k = 1; k < pts.length; k++) b.len.push(b.len[k - 1] + Math.hypot(pts[k].x - pts[k - 1].x, pts[k].y - pts[k - 1].y));
  b.s = 0; b.seg = 0;
}
function along(b, s) { // the point after s steps of the way, and the way it runs there; before the beginning straight back
  const L = b.len, P = b.pts, end = L[L.length - 1];
  if (P.length < 2 || end < 0.001) return { x: P[0].x, y: P[0].y, ang: b.ang };
  let k = 0; const t = clamp(s, -40, end); while (k < L.length - 2 && L[k + 1] < t) k++;
  let n = k; while (n < L.length - 2 && L[n + 1] - L[n] < 0.001) n++;
  const d = L[n + 1] - L[n] || 1, q = (t - L[n]) / d, ang = Math.atan2(P[n + 1].y - P[n].y, P[n + 1].x - P[n].x);
  return { x: P[n].x + (P[n + 1].x - P[n].x) * q, y: P[n].y + (P[n + 1].y - P[n].y) * q, ang };
}
// How much free ground lies across the way at a point, up to `half` to each side.
// The share of a shape's places that are ground at (x, y), looking along ang.
function fits(g, who, slots, x, y, ang) { let n = 0, all = 0; for (const [a, b] of slots) { const p = spot(x, y, ang, a, b); all++; if (g.map.passableAt(p.x, p.y, who)) n++; } return n / (all || 1); }
// At the end everybody stands as the ground allows: in his place if it is ground, else on the nearest free tile to it that nobody else has.
function places(g, who, slots, x, y, ang) { // slots: [id, [a, b], room he needs, the unit]; gives { id: [x, y] }
  const M = g.map, out = {}, lost = [], set = [], clear = (px, py, gap) => set.every((q) => Math.hypot(q[0] - px, q[1] - py) >= (q[2] + gap) * 0.4), look = look8(ang);
  const land = around(g, who, x, y, Math.ceil(Math.max(...slots.map(([, sl]) => Math.hypot(sl[0], sl[1])))) + 10), near = (i, j) => land.has(j * M.size + i);
  if (slots.length && slots[0][3].def.boat) { // boats: if one of them has no water there for its length, the whole fleet lies in the game's own rows, which know the bank
    const all = slots.map(([id, sl, , u]) => [id, spot(x, y, ang, sl[0], sl[1]), u]);
    if (all.every(([, p, u]) => near(Math.floor(p.x), Math.floor(p.y)) && lies(M, u.def, p.x, p.y, look))) for (const [id, p] of all) out[id] = [p.x, p.y];
    else for (const [u, p] of g.formation(x, y, slots.map((q) => q[3]))) out[u.id] = [p.x, p.y, (p.look - look) % 4 ? p.look : look];
    return out;
  }
  const great = new Map(slots.filter((q) => q[3].def.great).map((q) => [q[0], q[3]])), big = (id, px, py) => !great.has(id) || roomy(g, great.get(id), px, py); // a great machine stands only where its whole body has room
  for (const [id, sl, gap] of slots) { const p = spot(x, y, ang, sl[0], sl[1]); if (near(Math.floor(p.x), Math.floor(p.y)) && big(id, p.x, p.y)) { out[id] = [p.x, p.y]; set.push([p.x, p.y, gap]); } else lost.push([id, p, gap]); }
  for (const [id, p, gap] of lost.sort((a, b) => b[2] - a[2])) { // the broad ones choose first
    let best = null, bd = 1e9;
    for (const k of land.keys()) { const i = k % M.size, j = (k - i) / M.size, d = (i + 0.5 - p.x) ** 2 + (j + 0.5 - p.y) ** 2 + 0.6 * land.get(k); if (d < bd && clear(i + 0.5, j + 0.5, gap) && big(id, i, j)) { bd = d; best = [i, j]; } }
    if (best) { out[id] = [best[0] + 0.5, best[1] + 0.5]; set.push([best[0] + 0.5, best[1] + 0.5, gap]); }
  }
  return out;
}
// The ground round a spot that can be walked to from it, up to R tiles away and without a long way round: nobody is given a place behind a wall, across a river or in a gate. Map(tile -> steps).
function around(g, who, x, y, R) {
  const M = g.map, N = M.size, i0 = Math.floor(x), j0 = Math.floor(y), out = new Map(), row = [[i0, j0]], seen = new Set([j0 * N + i0]);
  if (!M.passable(i0, j0, who)) return out; out.set(j0 * N + i0, 0);
  for (const [i, j] of row) { const n = out.get(j * N + i); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const p = i + a, q = j + b, k = q * N + p; if (seen.has(k) || Math.max(Math.abs(p - i0), Math.abs(q - j0)) > R || !M.passable(p, q, who)) continue; seen.add(k); row.push([p, q]); out.set(k, n + 1); } }
  for (const [k, n] of out) { const i = k % N, j = (k - i) / N; if (n > (Math.abs(i - i0) + Math.abs(j - j0)) * 2 + 8 || (who < 100 && g.gateAt(i, j))) out.delete(k); }
  return out;
}
// Another free place for one who cannot get through to his own: near the middle of the troop, then near him.
function spare(g, u, b) {
  const M = g.map, gap = gapOf(u), taken = Object.keys(b.end).filter((id) => +id !== u.id && b.end[id]).map((id) => b.end[id]); let best = null, bd = 1e9;
  for (const [k, n] of around(g, b.who, b.x, b.y, 14)) { const i = k % M.size, x = i + 0.5, y = (k - i) / M.size + 0.5, d = n + 0.5 * Math.hypot(x - u.x, y - u.y); if (d >= bd || taken.some((q) => Math.hypot(q[0] - x, q[1] - y) < gap * 0.8) || !vacant(g, u, x, y)) continue; bd = d; best = [x, y]; }
  return best;
}
// The same for a boat: free water for its length, as near as may be to the berth it does not get into.
function berth(g, u, b, a, look) {
  const M = g.map, c = Math.cos(look * EIGHTH), s = Math.sin(look * EIGHTH), all = Object.keys(b.end).map((id) => [g.byId.get(+id), b.end[id]]).filter(([v, e]) => e && v && !v.dead && v !== u).map(([v, e]) => (v.order ? { x: e[0], y: e[1] } : v)); let best = null, bd = 1e9;
  for (const k of around(g, b.who, b.x, b.y, Math.ceil(b.far) + 12).keys()) { const i = k % M.size, x = i + 0.5, y = (k - i) / M.size + 0.5, d = Math.hypot(x - a.x, y - a.y) + 0.4 * Math.hypot(x - u.x, y - u.y); if (d < bd && lies(M, u.def, x, y, look) && all.every((v) => Math.abs((v.x - x) * c + (v.y - y) * s) > 6.4 || Math.abs((v.y - y) * c - (v.x - x) * s) > 2.3)) { bd = d; best = [x, y, look]; } }
  return best;
}
const vacant = (g, u, x, y) => { let ok = g.map.passableAt(x, y, via(u)) && roomy(g, u, x, y); if (ok) g.forUnitsNear(x, y, u.def.great ? 3 : 1.6, (v) => { if (v !== u && !v.dead && Math.hypot(v.x - x, v.y - y) < (gapOf(u) + gapOf(v)) * 0.45) ok = false; }); return ok; };
const stand = (g, b, men) => { b.end = places(g, b.who, men.filter((u) => b.slots[u.id]).map((u) => [u.id, b.slots[u.id], gapOf(u), u]), b.x, b.y, b.look ?? b.ang); };
function free(g, who, p, half) {
  const rx = -Math.sin(p.ang), ry = Math.cos(p.ang); let w = 0;
  if (!g.map.passableAt(p.x, p.y, who)) return 0;
  for (const way of [-1, 1]) { let t = 0.5; while (t <= half + 0.01 && g.map.passableAt(p.x + rx * t * way, p.y + ry * t * way, who)) t += 0.5; w += t - 0.5; }
  return w + 0.5;
}
const bodies = (g) => (g.vyuhas ||= { n: 0, list: {} });
const bodyOf = (g, u) => (g.vyuhas && u.order && (u.order.t === 'form' ? g.vyuhas.list[u.order.band] : u.order.t === 'attack' && u.order.resume && u.order.resume.t === 'form' ? g.vyuhas.list[u.order.resume.band] : null)) || null;
const menOf = (g, b) => b.ids.map((id) => g.byId.get(id)).filter((u) => u && !u.dead && bodyOf(g, u) === b);

// How far a man of a body still has to go on its way; null for one who goes by himself.
export function togo(g, u) {
  const b = u.order && u.order.t === 'form' ? bodyOf(g, u) : null; if (!b || b.mode === 'apart') return null; const end = b.len[b.len.length - 1], sl = b.slots[u.id], r = b.mode === 'file' && b.file.at[u.id];
  if (b.done) { const e = b.end && b.end[u.id]; return e ? Math.hypot(e[0] - u.x, e[1] - u.y) : 0; } return end - (r ? b.file.h - r[0] : b.s - (sl ? sl[1] : 0));
}
function begin(g, units, kind, goal, { amove = false, look = null, wide = 0, from = null, stood = null } = {}) {
  const B = bodies(g), who = via(units[0]), n = units.length;
  let x = units.reduce((s, u) => s + u.x, 0) / n, y = units.reduce((s, u) => s + u.y, 0) / n;
  if (from) { x = from.x; y = from.y; }
  if (!g.map.passableAt(x, y, who) || !units.some((u) => g.map.lineClear(x, y, u.x, u.y, who))) { const u = units.reduce((m, v) => (Math.hypot(v.x - x, v.y - y) < Math.hypot(m.x - x, m.y - y) ? v : m)); x = u.x; y = u.y; }
  const b = { id: ++B.n, who, kind, ids: units.map((u) => u.id), x, y, ang: 0, amove, look, wide, mode: 'form', pace: Math.min(...units.map((u) => g.quick(u))) * (who >= 100 ? 0.85 : 1), next: [] };
  route(g, b, goal);
  b.ang = from ? from.ang : b.len[b.len.length - 1] > 1.5 ? along(b, 0).ang : look !== null ? look : (units[0].dir || 0) * EIGHTH;
  if (!from && stood !== null && Math.abs(turn(stood, b.ang)) < 1.1) b.ang = stood; // a small turn: they wheel as they go, and nobody changes his place
  // Does the shape find ground where they are sent?  If less than four in five have a place there, the front is made narrower step by step; if that does not help, they go in column.
  const end = b.len[b.len.length - 1], endAng = look !== null ? look : end > 1.5 ? along(b, end).ang : b.ang;
  const fitted = ground(g, who, units, kind, b.goal.x, b.goal.y, endAng, wide), sh = fitted.sh; if (fitted.tight) b.tight = true; // no front is narrow enough for the place: they keep their ranks as far as the ground allows, then everybody finds his own way and stands as near his place as he can
  settle(sh, units, x, y, b.ang);
  b.slots = {}; for (const [u, p] of sh.slots) b.slots[u.id] = p;
  b.half = sh.half; b.deep = sh.deep; b.far = sh.far;
  if (who >= 100 && !from && end > 6) { // no boat turns round to fall in behind: the fleet forms ahead of where it lies, and the last ones wait until the others have drawn past them
    const c = Math.cos(b.ang), s = Math.sin(b.ang), need = Math.max(0, ...units.map((u) => (u.x - x) * c + (u.y - y) * s + b.slots[u.id][1])); b.s = Math.min(need, end * 0.6); const p = along(b, b.s); b.x = p.x; b.y = p.y; b.ang = p.ang;
  }
  B.list[b.id] = b;
  for (const u of units) { u.order = { t: 'form', band: b.id }; u.path = null; if (u.vyuha) delete u.vyuha.rank; }
  return b;
}
function route(g, b, goal) {
  const at = g.map.nearestPassable(Math.floor(goal.x), Math.floor(goal.y), 12, b.who), to = at && !g.map.passableAt(goal.x, goal.y, b.who) ? { x: at[0] + 0.5, y: at[1] + 0.5 } : { x: goal.x, y: goal.y };
  const path = Math.hypot(to.x - b.x, to.y - b.y) < 0.05 ? [] : g.map.findPath(b.x, b.y, to, b.who < 100 && b.ids.some((id) => g.byId.get(id)?.def.great) ? b.who + 50 : b.who); // with a great machine among them all go by the broad way
  lay(b, [{ x: b.x, y: b.y }, ...path]); b.goal = to; b.done = 0; b.stall = 0; b.open = 0;
  if (b.mode === 'file') b.mode = 'form';
}

// One step of every body: the point goes on along its way, turns, waits for those who are behind, falls into column before a narrow place and forms again behind it.
export function stepBodies(g, dt) {
  const B = g.vyuhas; if (!B) return;
  for (const id in B.list) stepBody(g, B.list[id], dt);
}
function stepBody(g, b, dt) {
  const men = menOf(g, b);
  if (!men.length) { delete g.vyuhas.list[b.id]; return; }
  if (men.length !== b.ids.length) b.ids = men.map((u) => u.id);
  const march = men.filter((u) => u.order.t === 'form');
  if (march.length < men.length) b.fight = g.time;
  const sea = b.who >= 100, halt = b.fight !== undefined && g.time - b.fight < 1.2, end = b.len[b.len.length - 1];
  // how far the men are behind their places
  let lag = 0;
  for (const u of march) { const a = aims.get(u); if (!a || a.wait || a.out || a.band !== b.id) continue; const d = Math.hypot(a.x - u.x, a.y - u.y); if (d < (sea ? 40 : 12) && d > lag) lag = d; }
  if (!b.done && !halt && !b.round && !b.next.length && (b.probe2 = (b.probe2 || 0) - dt) <= 0) { // tight ground at the goal: where the ranks no longer find room ahead, everybody finds his own way to his place
    b.probe2 = 0.3; const p = along(b, Math.min(end, b.s + b.deep / 2 + 2));
    if (b.tight ? end - b.s < 3 || (b.stall > 2 && b.s > 3) || fits(g, b.who, Object.values(b.slots), p.x, p.y, p.ang) < 0.8 : end - b.s < 14 && end - b.s > 0.5 && ((b.stall > 5 && b.s > 3) || (end - b.s > b.deep / 2 + 2 && fits(g, b.who, Object.values(b.slots), p.x, p.y, p.ang) < 0.7))) { const q = along(b, end); b.s = end; b.x = q.x; b.y = q.y; b.ang = b.look ?? q.ang; b.mode = 'form'; b.file = null; arrive(g, b, march); }
  }
  if (b.mode === 'apart' && !b.done) { // the boats come through a strait one by one
    let behind = 0; for (const u of march) { const a = aims.get(u); if (!a || Math.hypot(a.x - u.x, a.y - u.y) > 5) behind++; }
    if (behind <= march.length * 0.1 || g.time - b.since > 150) { b.mode = 'form'; if (b.s >= end - 0.01) arrive(g, b, march); else { const sh = { slots: new Map(march.map((u) => [u, b.slots[u.id]])) }; settle(sh, march, b.x, b.y, b.ang); for (const [u, p] of sh.slots) b.slots[u.id] = p; } }
  } else if (!b.done && !halt) {
    const here = along(b, b.s), want = b.s >= end - 0.001 && b.look !== null && b.look !== undefined ? b.look : here.ang;
    let f = b.mode === 'file' ? clamp(1 - (lag - 1.5) / 3, b.file.gate ? 0.8 : 0.5, 1) : sea ? clamp(1 - (lag - 2) / 8, 0.3, 1) : clamp(1 - (lag - 0.35) / 1.2, 0, 1);
    if (f < 0.3) { b.stall += dt; if (b.stall > 5) f = Math.max(f, 0.5); if (b.stall > 8) b.stall = 0; } else if (f > 0.8) b.stall = 0; // one who cannot come does not hold up all the others for ever
    if (b.mode === 'form') {
      const d = turn(b.ang, want), w = (b.pace / Math.max(1.2, b.far)) * Math.max(f, 0.2) * dt;
      if (Math.abs(d) > 2.2 && b.s < 0.5) { b.ang = want; const sh = { slots: new Map(march.filter((u) => b.slots[u.id]).map((u) => [u, b.slots[u.id]])) }; settle(sh, [...sh.slots.keys()], b.x, b.y, want); for (const [u, p] of sh.slots) b.slots[u.id] = p; } // right about: nobody wheels, everybody turns round, and who was behind is in front now
      else b.ang += clamp(d, -w, w);
      f *= clamp(1.25 - Math.abs(d) / 0.5, 0, 1); // while it wheels the point stands
    } else b.ang = here.ang;
    if (b.mode === 'file') { const F = b.file; F.h = Math.min(F.h + b.pace * f * dt, end + F.tail + 2); b.s = Math.min(end, F.h, F.out !== undefined ? F.out + b.deep / 2 + 1.5 : 1e9); } // behind the narrow place the point waits until the column has come through
    else b.s = Math.min(end, b.s + b.pace * f * dt);
    const p = along(b, b.s); b.x = p.x; b.y = p.y; if (sea) b.v = b.pace * f;
    if ((b.probe = (b.probe || 0) - dt) <= 0) { b.probe = 0.25; narrow(g, b, march, end); }
    if (b.s >= end - 0.001 && (b.mode === 'file' || Math.abs(turn(b.ang, b.look ?? b.ang)) < 0.03)) arrive(g, b, march);
  }
  if (sea && (b.swap = (b.swap || 0) - dt) <= 0) { b.swap = 0.5; change(g, b, march); }
  // where everybody is to be now
  const moving = !b.done && !halt;
  for (const u of march) {
    const sl = b.slots[u.id] || (b.slots[u.id] = [0, b.deep / 2 + 1]); let a = aims.get(u);
    if (!a || a.band !== b.id) { a = { band: b.id, t: 0, k: 1 }; aims.set(u, a); }
    a.moving = moving; a.lone = !!b.done || b.mode === 'apart'; a.wait = a.out = false;
    const F = b.mode === 'file' ? b.file : null; let r = F && F.at[u.id]; if (F && !r) { r = F.at[u.id] = [F.tail + longOf(u) / 2, 0, b.s, 0]; F.tail += longOf(u); } // one who comes back from a fight joins at the end
    if (F && F.out !== undefined && F.h - r[0] >= F.out + 0.5) a.out = true; // he is through: to his place in the body that forms behind the narrow place
    if (F && !a.out) {
      const sk = F.h - r[0], su = r[2], side = r[3];
      if (sk < su - side * 2.4 - 0.5) { a.wait = true; a.x = u.x; a.y = u.y; continue; } // his turn has not come: he stands until the column has drawn past him
      const p = along(b, Math.max(sk, su - side)); a.x = p.x - Math.sin(p.ang) * r[1]; a.y = p.y + Math.cos(p.ang) * r[1]; a.ang = p.ang; a.held = sk < su - side;
      if (!g.map.passableAt(a.x, a.y, via(u))) { a.x = p.x; a.y = p.y; }
    } else {
      if ((a.t -= dt) <= 0) { a.t = 0.3 + (u.id % 5) * 0.02; a.k = fit(g, u, b.x, b.y, b.ang, sl[0], sl[1], !!b.done || b.mode === 'apart').k; }
      const e = b.done && b.end && b.end[u.id], p = e ? { x: e[0], y: e[1] } : spot(b.x, b.y, b.ang, sl[0], sl[1], a.k); a.x = p.x; a.y = p.y; a.ang = b.done ? b.look ?? b.ang : b.ang; a.held = false;
      if (b.done && !a.until) a.until = g.time + 25 + (Math.hypot(a.x - u.x, a.y - u.y) / g.quick(u)) * 3; // so long he may look for his place at the most
    }
  }
}
// Before a narrow place the body falls into column; behind it, with room again, it forms.
function narrow(g, b, march, end) {
  const broad = 2 * b.half + 0.7, need = Math.min(broad, Math.max(3, broad * 0.5));
  if (b.kind === 'column' || broad < 2.2 || (b.tight && !b.round && !b.next.length)) return;
  if (b.mode === 'form') {
    const L = b.deep / 2 + 1.5; if (end - b.s < L + 1) return; // at the goal they stand as the ground allows
    let w = 99, at = null; for (const d of [L, L * 0.5, L + 1.2]) { const p = along(b, b.s + d), f = free(g, b.who, p, b.half + 0.5); if (f < w) { w = f; at = b.s + d; } }
    if (w >= need) return;
    if (b.who >= 100) { water(g, b, end, need); return; }
    const files = clamp(Math.floor((w - 0.2) / (b.who >= 100 ? gapOf(march[0]) : 0.7)), 1, 3), K = stretch(march), seq = [...march].sort((p, q) => { const a = b.slots[p.id], c = b.slots[q.id]; return a[1] + Math.abs(a[0]) - c[1] - Math.abs(c[0]) || p.id - q.id; });
    const F = b.file = { at: {}, tail: 0, h: 0, was: 0 }; if (seq.some((u) => u.def.great)) F.gate = at; // with great machines among them they do not form again before they have come to the narrow place
    for (const s of file(seq, files)) { const sl = b.slots[s.u.id]; F.at[s.u.id] = [s.b * K, s.a, b.s - sl[1], Math.abs(sl[0])]; F.tail = Math.max(F.tail, s.b * K + longOf(s.u) / 2); }
    F.h = F.was = b.s; b.mode = 'file'; b.open = 0;
  } else {
    const F = b.file, p = along(b, b.s), w = free(g, b.who, p, b.half + 0.5);
    if (F.gate > b.s) F.was = b.s; else if (F.out === undefined) { b.open = w >= need ? b.open + b.s - F.was : 0; F.was = b.s; if (b.open >= 1) F.out = b.s - b.open; } // room again: here the body forms anew
    else if (w < need && b.s < F.out + b.deep / 2 + 1.4) { delete F.out; b.open = 0; F.was = b.s; F.h = b.s; }
    else if (march.every((u) => !F.at[u.id] || F.h - F.at[u.id][0] >= F.out + 0.5)) { b.mode = 'form'; b.ang = p.ang; b.file = null; }
  }
}
// Boats before a strait: each sails through by itself, as boats do that keep no formation, to its place in the first broad water behind it. There the fleet waits for the last and goes on.
function water(g, b, end, need) {
  const L = b.deep + 9; let from = null, s = b.s + b.deep / 2 + 2;
  for (; s < end; s += 1) { const ok = free(g, b.who, along(b, s), b.half + 0.5) >= need; if (!ok) from = null; else { from ??= s; if (s - from >= L) break; } }
  b.s = s < end ? s - 1.5 - b.deep / 2 : end; // well clear of the mouth, so that nobody lies in the way of those who are still coming
  const p = along(b, b.s); b.x = p.x; b.y = p.y; b.ang = p.ang; b.v = 0; b.mode = 'apart'; b.since = g.time;
}
// Boats: whoever lies in the way of another takes the place farther in and leaves him his own, as in js/boats.js. So nobody has to squeeze past those who have arrived.
function change(g, b, march) {
  const at = (u) => { const e = b.done && b.end && b.end[u.id], sl = b.slots[u.id]; return e ? { x: e[0], y: e[1] } : spot(b.x, b.y, b.ang, sl[0], sl[1], (aims.get(u) || { k: 1 }).k); }, sq = (u, p) => (u.x - p.x) ** 2 + (u.y - p.y) ** 2;
  const all = Object.keys(b.slots).map((id) => g.byId.get(+id)).filter((u) => u && !u.dead && (!u.order || march.includes(u)));
  for (const u of march) for (const v of all) {
    if (u === v || Math.hypot(u.x - v.x, u.y - v.y) > 7.5) continue; const p = at(u), q = at(v);
    if (sq(u, p) < 6 || sq(u, p) + sq(v, q) - sq(u, q) - sq(v, p) < 6 || !g.map.lineClear(u.x, u.y, q.x, q.y, b.who) || !g.map.lineClear(v.x, v.y, p.x, p.y, b.who)) continue;
    [b.slots[u.id], b.slots[v.id]] = [b.slots[v.id], b.slots[u.id]]; if (b.end) [b.end[u.id], b.end[v.id]] = [b.end[v.id], b.end[u.id]];
    if (!v.order) { v.order = { t: 'form', band: b.id }; v.path = null; if (!b.ids.includes(v.id)) b.ids.push(v.id); march.push(v); }
    for (const w of [u, v]) { w.path = null; w.lie = w.tries = 0; delete w.order.tries; const a = aims.get(w); if (a) { a.mark = null; a.t = 0; delete a.until; } }
  }
}
function arrive(g, b, march) {
  if (b.mode === 'file') { b.mode = 'form'; b.file = null; b.ang = along(b, b.s).ang; if (b.look !== null && b.look !== undefined) return; }
  if (b.round) { const r = b.round; r.i = (r.i + 1) % r.pts.length; b.look = null; route(g, b, r.pts[r.i]); return; } // a patrol turns back
  if (b.next.length) { const leg = b.next.shift(); b.amove = leg.amove; b.look = leg.look ?? null; route(g, b, leg); return; }
  b.done = g.time; stand(g, b, menOf(g, b)); if (b.amove) for (const u of menOf(g, b)) if (!u.order || u.order.t === 'form') g.goesOn(u, { look: b.look ?? undefined }); // an attack does not end in sight of the enemy's houses
  for (const u of march) { const a = aims.get(u); if (a) { a.t = 0; delete a.until; } }
}
// The man himself: called for everybody whose order is 'form'.
const MATES = 12; // as in js/game.js
export function marchStep(g, u, o, dt) {
  const b = g.vyuhas && g.vyuhas.list[o.band];
  if (!b) { u.order = null; u.path = null; return; }
  if (b.amove && (u.scanT -= dt) <= 0) { // they keep their ranks until the first of them touches the enemy, then they fight as ever
    u.scanT = 0.5; const open = !g.mission && !u.def.boat, hot = b.fight !== undefined && g.time - b.fight < (open ? 3 : 2), t = g.foeFor(u) || (open && hot && !u.firm && u.def.atk > 0 && !u.def.walls && g.findEnemyNear(u, MATES, true)) || null, far = range(g.players[u.owner], u.def); // open matches: while one of them fights the others do not stand behind him and wait
    if (t && (hot || g.dist(u, t) <= (u.def.projectile ? far : far + 2.2))) { u.order = { t: 'attack', id: t.id, resume: o }; u.path = null; b.fight = g.time; return; }
  }
  const a = aims.get(u);
  if (!a || a.band !== b.id) { g.setAnim(u, 'idle'); return; }
  if (a.wait) { g.setAnim(u, 'idle'); u.path = null; return; }
  const near = u.def.boat ? steer(g, u, a, dt, b) : reach(g, u, a, dt);
  if (u.def.boat && a.lone && !near) { // two that lie across each other in the mouth of a strait: whoever has not come away for six seconds draws back into free water, and tries again
    if (a.off || Math.hypot(a.x - u.x, a.y - u.y) < u.def.long) a.spot = null; else if (!a.spot || Math.hypot(a.spot.x - u.x, a.spot.y - u.y) > 1.5) a.spot = { x: u.x, y: u.y, t: g.time };
    else if (g.time - a.spot.t > 6 + (u.id % 4)) { a.off = clearing(g, u, a); a.spot = null; u.path = null; a.sea = null; }
  }
  if (!b.done) return;
  const e = b.end && b.end[u.id], look = (e && e[2]) ?? look8(b.look ?? b.ang), rest = () => { u.order = null; u.path = null; if (u.def.boat) delete u.swung; g.lookTo(u, look); g.setAnim(u, 'idle'); };
  if (near) { rest(); told(u).rank = { x: u.x, y: u.y, look }; return; } // he stands in his place: the march is over for him
  // As long as he gets on he walks on, however far it is: nobody is left behind. Only who has not come a step farther for five seconds, or wanders about for ever, is given another free place near the others; after three of them he stays where he is.
  if (u.jam > g.time - 2) { a.until += dt; a.mark = null; return; } // a great machine that is held up by another one has all the time it needs
  if (a.mark && a.mark.b === b.id && Math.hypot(u.x - a.mark.x, u.y - a.mark.y) < 1 ? g.time - a.mark.t < 5 : (a.mark = { b: b.id, x: u.x, y: u.y, t: g.time })) if (g.time < a.until) return;
  a.mark = null; delete a.until; u.path = null;
  if (u.def.boat && Math.hypot(a.x - u.x, a.y - u.y) > u.def.long && (u.order.tries = (u.order.tries || 0) + 1) <= 20) { if (u.order.tries % 4 === 0) { const p = berth(g, u, b, a, look); if (p) b.end[u.id] = p; } return; } // a boat waits longer: others may lie in the strait before it; then another berth is looked for
  if ((u.order.tries = (u.order.tries || 0) + 1) <= 3 && Math.hypot(a.x - u.x, a.y - u.y) > 0.6) { const p = u.def.boat ? null : spare(g, u, b); if (p) { b.end[u.id] = p; return; } }
  const p = u.def.boat || vacant(g, u, u.x, u.y) ? null : spare(g, u, b); rest();
  if (p) u.order = { t: 'move', x: p[0], y: p[1], auto: true };
}
// Free water some tiles off, with no other boat in it, rather away from where it wants to go.
function clearing(g, u, a) {
  let best = null, low = 1e9;
  for (const r of [5, 8, 11]) for (let k = 0; k < 8; k++) {
    const x = u.x + Math.cos(k * EIGHTH) * r, y = u.y + Math.sin(k * EIGHTH) * r; if (!g.map.passableAt(x, y, via(u)) || !g.map.lineClear(u.x, u.y, x, y, via(u)) || !lies(g.map, u.def, x, y, k)) continue;
    let n = 0; g.forUnitsNear(x, y, 5, (v) => { if (v !== u && !v.dead && v.def.boat && Math.hypot(v.x - x, v.y - y) < 5) n++; }); const d = n * 20 + r - Math.hypot(a.x - x, a.y - y) * 0.5 + ((k + u.id) % 8) * 0.1; if (d < low) { low = d; best = { x, y, t: g.time + 7 }; }
  }
  return best;
}
// A boat on the march. It has weight, turns slowly and runs out before it lies still: so it steers for a point ahead of its place, faster when it is behind and slower when it is ahead.
const AHEAD = 2.6;
function steer(g, u, a, dt, b) {
  const who = via(u), o = u.order, dx = a.x - u.x, dy = a.y - u.y, d = Math.hypot(dx, dy);
  if (a.lone && a.off) { if (g.time < a.off.t && !g.walk(u, dt, { x: a.off.x, y: a.off.y })) return false; a.off = null; a.sea = null; u.path = null; }
  if (a.lone) { // to its berth, or through a strait, it sails as every boat does
    const key = `${b.done || b.since} ${Math.round(a.x)} ${Math.round(a.y)}`; if (a.sea !== key) { a.sea = key; u.path = null; delete o.pace; delete o.hold; }
    if (!b.done && !u.path && d < 2) { g.setAnim(u, 'idle'); return false; }
    const end = g.walk(u, dt, { x: a.x, y: a.y }); if (end) u.path = null; return end && d < u.def.long;
  }
  a.sea = null;
  if (!a.moving && d < 0.8) { u.path = null; g.setAnim(u, 'idle'); return false; }
  const c = Math.cos(a.ang), s = Math.sin(a.ang), on = dx * c + dy * s; o.pace = clamp((a.moving && !a.held ? b.v || 0 : 0) + on * 0.9 + Math.abs(dy * c - dx * s) * 0.4, 0.05, g.quick(u));
  if ((a.see = (a.see || 0) - dt) <= 0 || !u.path || u.pathI >= u.path.length) {
    a.see = 0.25; const at = [1, 0.5, 0].map((k) => ({ x: a.x + c * AHEAD * k, y: a.y + s * AHEAD * k })).find((p) => g.map.passableAt(p.x, p.y, who) && g.map.lineClear(u.x, u.y, p.x, p.y, who));
    if (at) { u.goal = at; u.path = [at]; u.pathI = 0; a.round = 0; } else if (!a.round || !u.path || u.pathI >= u.path.length || g.time - a.round > 1.5) { a.round = g.time; g.pathTo(u, { x: a.x, y: a.y }); }
  }
  g.setAnim(u, 'walk'); g.follow(u, dt); return false;
}

// The press can push a man over the corner between two trees into a hole of one tile, from which no way leads out. Back over the corner: the middle of the free tile across it.
function hole(g, u, who) {
  const i = Math.floor(u.x), j = Math.floor(u.y); if (who >= 100 || [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => g.map.passable(i + a, j + b, who))) return null;
  const c = [[1, 1], [1, -1], [-1, 1], [-1, -1]].find(([a, b]) => g.map.passable(i + a, j + b, who)); return c ? { x: i + c[0] + 0.5, y: j + c[1] + 0.5 } : null;
}
// One step towards a point that may itself move. True when he is on it.
function reach(g, u, a, dt) {
  const who = via(u), dx = a.x - u.x, dy = a.y - u.y, d = Math.hypot(dx, dy), o = u.order;
  if (u.waits > g.time) { g.setAnim(u, 'idle'); return false; } // a great machine lets another one go first
  if (d < 0.03) { u.path = null; g.setAnim(u, a.moving && !a.held ? 'walk' : 'idle'); if (a.ang !== undefined) u.dir = look8(a.ang); return true; }
  if ((a.see = (a.see || 0) - dt) <= 0) { a.see = 0.4; a.clear = !u.def.boat && (d < 1 || g.map.lineClear(u.x, u.y, a.x, a.y, way(u))); if (!a.clear) u.path = null; }
  if (a.clear) {
    const st = Math.min(d, g.quick(u) * dt), nx = u.x + (dx / d) * st, ny = u.y + (dy / d) * st;
    const slips = Math.floor(nx) !== Math.floor(u.x) && Math.floor(ny) !== Math.floor(u.y) && !g.map.passableAt(nx, u.y, who) && !g.map.passableAt(u.x, ny, who); // over the corner between two trees, into a hole from which no way leads out
    if ((g.map.passableAt(nx, ny, who) && !slips) || !g.map.passableAt(u.x, u.y, who)) {
      u.x = nx; u.y = ny; u.path = null; if (o) o.hold = 0;
      if (d > 0.3) g.face(u, dx, dy); else if (a.ang !== undefined) u.dir = look8(a.ang);
      g.setAnim(u, st > g.quick(u) * dt * 0.15 || a.moving ? 'walk' : 'idle');
      return d <= st + 0.02;
    }
    a.clear = false; u.path = null;
  }
  if (!a.pit && u.short && o && o.hold > 0) a.pit = hole(g, u, who);
  if (a.pit) { const h = a.pit, l = Math.hypot(h.x - u.x, h.y - u.y), st = Math.min(l, g.quick(u) * dt); if (l < 0.05) { a.pit = null; a.see = o.hold = 0; } else { u.x += ((h.x - u.x) / l) * st; u.y += ((h.y - u.y) / l) * st; g.face(u, h.x - u.x, h.y - u.y); g.setAnim(u, 'walk'); } u.path = null; return false; }
  const end = g.walk(u, dt, { x: a.x, y: a.y }); // round a house or through a gate: the way everybody finds
  if (end) { u.path = null; a.see = 0; }
  return false;
}

// ------------------------------------------------------------ the orders
// The gate or piece of wall of an enemy through which the way there is much shorter than round about, or null.
function barrier(g, men, x, y) {
  const n = men.length, cx = men.reduce((s, u) => s + u.x, 0) / n, cy = men.reduce((s, u) => s + u.y, 0) / n, u = men.reduce((a, c) => (Math.hypot(c.x - cx, c.y - cy) < Math.hypot(a.x - cx, a.y - cy) ? c : a)), straight = Math.hypot(x - u.x, y - u.y);
  if (straight < 12) return null; const way = g.map.findPath(u.x, u.y, { x, y }, via(u)); if (g.map.reached) { let long = 0, a = u; for (const p of way) { long += Math.hypot(p.x - a.x, p.y - a.y); a = p; } if (long < straight * 1.5 + 14) return null; }
  const b = g.byId.get(g.map.findPath(u.x, u.y, { x, y }, via(u), (id) => { const w = g.byId.get(id); return w ? 4 + (w.hp / 60) * (w.def.sacred || w.def.inn || w.fled ? 99 : 1) : 4; }));
  return b && b.kind === 'building' && (b.def.line || b.def.door) && g.foe(b.owner, u.owner) && !b.fled && !b.dead ? b : null;
}
// Sent into a walled town, or against a house in it: not in a long file round all of it, but up to the gate or the weakest place of the wall, all together, and through it. Returns those who are not told so here.
// then: what they do once they are through (without it: fight their way to that place).
export function storm(g, units, x, y, then = null) {
  if (g.mission) return units; const men = units.filter((u) => soldier(u) && !u.def.boat && u.def.atk > 0), b = men.length > 5 && barrier(g, men, x, y); if (!b) return units;
  const mx = men.reduce((s, u) => s + u.x, 0) / men.length, my = men.reduce((s, u) => s + u.y, 0) / men.length, d = Math.hypot(b.x - mx, b.y - my), k = d > 14 ? (d - 9) / d : 0, slow = Math.min(...men.map((u) => g.quick(u)));
  if (k) { const at = g.map.nearestPassable(Math.floor(mx + (b.x - mx) * k), Math.floor(my + (b.y - my) * k), 6, via(men[0])); g.cmdMove(men, at ? at[0] + 0.5 : b.x, at ? at[1] + 0.5 : b.y, true, false, false); }
  for (const u of men) { if (u.vyuha) delete u.vyuha.rank; const go = { t: 'attack', id: b.id, breach: true, storm: 1, resume: then ? { ...then } : { t: 'amove', x, y } }; if (k && u.order && u.order.t === 'amove') { u.order.pace = slow; u.order.then = go; } else { u.order = go; u.path = null; u.repathT = 0; } }
  return units.filter((u) => !men.includes(u));
}
// Go there. Those who keep a formation march as one body at the pace of the slowest; "each at his own speed" (rush) lets everybody run to his place.
// Without a formation they go as ever, but the soldiers at the pace of their slowest unless told to run; villagers never wait for anybody.
// opt: { amove, add, look (the way they face at the end, in radians), wide (how broad the front is to be), kind (the formation for those who keep none) }
export function march(g, units, x, y, opt = {}) {
  if (g.mission && g.mission.aim) units = units.filter((u) => !g.mission.aim(g, u, x, y));
  if (!units.length) return null;
  if (opt.amove && !opt.add) { units = storm(g, units, x, y); if (!units.length) return null; }
  const stood = units.length > 1 && units.every((u) => u.vyuha && u.vyuha.rank && !u.order) ? units[0].vyuha.rank.look * EIGHTH : null; // they stand in their ranks and look this way
  for (const u of units) if (u.vyuha) delete u.vyuha.rank;
  const { amove = false, add = false, look = null, wide = 0 } = opt, kind = kindOf(units) || (units.filter(soldier).length > 1 && opt.kind) || null, rush = units.every((u) => !soldier(u) || (u.vyuha && u.vyuha.rush));
  if (!kind) {
    g.cmdMove(units, x, y, amove, add, false);
    const men = units.filter(soldier);
    if (!rush && men.length > 1) { const slow = [0, 1].map((w) => Math.min(...men.filter((u) => !!u.def.boat === !!w).map((u) => g.quick(u)))); for (const u of men) { const pace = slow[u.def.boat ? 1 : 0]; let o = u.order; if (!o) continue; if (o.t === 'attack' && o.resume) o = o.resume; while (o.then) o = o.then; if (o.t === 'move' || o.t === 'amove') o.pace = u.def.cls === 'gun' && !u.def.front ? pace * 0.93 : pace; } }
    return null;
  }
  const work = units.filter((u) => !soldier(u) && !formOf(u)); // villagers who were never drilled go their own way and wait for nobody
  if (work.length) { g.cmdMove(work, x, y, false, add, false); units = units.filter((u) => !work.includes(u)); }
  for (const u of units) told(u).form = kind;
  let out = null;
  const by = new Map(); for (const u of units) { const w = via(u); if (!by.has(w)) by.set(w, []); by.get(w).push(u); } // boats and men each among themselves
  for (const group of by.values()) {
    if (group.length < 2 || (group[0].def.boat && g.map.dry(x, y) && group.some((u) => u.guests && u.guests.length))) { g.cmdMove(group, x, y, amove, add, false); continue; } // boats sent to the bank to set men ashore: each goes there by itself
    if (rush) { // everybody runs to the place he will have
      const cx = group.reduce((s, u) => s + u.x, 0) / group.length, cy = group.reduce((s, u) => s + u.y, 0) / group.length, ang = look !== null ? look : Math.atan2(y - cy, x - cx);
      const at = g.map.nearestPassable(Math.floor(x), Math.floor(y), 12, via(group[0])); if (!at) continue;
      const ok = g.map.passableAt(x, y, via(group[0])), places = placesAt(g, group, kind, ok ? x : at[0] + 0.5, ok ? y : at[1] + 0.5, ang, wide);
      for (const u of group) { const p = places.get(u) || { x: ok ? x : at[0] + 0.5, y: ok ? y : at[1] + 0.5 }; /* a clearing with fewer places than men: the others press up to it */ g.cmdMove([u], p.x, p.y, amove, add, false); let o = u.order; while (o && o.then) o = o.then; if (o && (o.t === 'move' || o.t === 'amove')) o.look = p.look; }
      continue;
    }
    const old = bodyOf(g, group[0]), same = old && old.ids.length === group.length && group.every((u) => bodyOf(g, u) === old);
    if (add && same && !old.done) { old.next.push({ x, y, amove, look }); out = old; continue; } // a way in several stages
    out = begin(g, group, kind, { x, y }, { amove, look, wide, from: same && !old.done && old.mode === 'form' && !wide ? { x: old.x, y: old.y, ang: old.ang } : null, stood: wide ? null : stood });
  }
  return out;
}
// The formation most of them keep; null when fewer than half keep any.
function kindOf(units) {
  const n = {}; let best = null, most = 0;
  for (const u of units) { const k = formOf(u); if (k) { n[k] = (n[k] || 0) + 1; if (n[k] > most) { most = n[k]; best = k; } } }
  const all = Object.values(n).reduce((a, c) => a + c, 0);
  return all * 2 >= units.length ? best : null;
}
// Choose a formation (kind: a key of FORMS, or null for "as they stand"). They form at once where they are; a troop on the march goes on in the new shape.
export function form(g, units, kind) {
  units = units.filter((u) => u.kind === 'unit' && !u.dead);
  if (!units.length) return;
  const old = bodyOf(g, units[0]), going = old && !old.done && units.every((u) => bodyOf(g, u) === old) ? old : null;
  for (const u of units) { if (kind) told(u).form = kind; else if (u.vyuha) { delete u.vyuha.form; delete u.vyuha.rank; } }
  if (!kind) { // they go on as a crowd
    if (going) { const to = going.goal, am = going.amove; g.cmdMove(units, to.x, to.y, am, false, true); }
    else for (const u of units) if (u.order && u.order.t === 'form') { u.order = null; u.path = null; }
    return;
  }
  if (units.length < 2) return;
  if (going) { const b = begin(g, units, kind, going.goal, { amove: going.amove, look: going.look, wide: 0 }); b.next = going.next; b.round = going.round; return; }
  const by = new Map(); for (const u of units) { const w = via(u); if (!by.has(w)) by.set(w, []); by.get(w).push(u); }
  for (const group of by.values()) {
    if (group.length < 2) continue;
    const n = group.length, x = group.reduce((s, u) => s + u.x, 0) / n, y = group.reduce((s, u) => s + u.y, 0) / n;
    const dirs = [0, 0, 0, 0, 0, 0, 0, 0]; for (const u of group) dirs[u.dir || 0]++;
    // on the march as a crowd: they take the formation and go on to where they were sent
    const on = group.map((u) => { let o = u.order; if (o && o.t === 'attack' && o.resume) o = o.resume; while (o && o.then && o.then.x !== undefined) o = o.then; return o && (o.t === 'move' || o.t === 'amove') ? o : null; }).filter(Boolean);
    if (on.length > n / 2) { const gx = on.reduce((s, o) => s + o.x, 0) / on.length, gy = on.reduce((s, o) => s + o.y, 0) / on.length; if (on.every((o) => Math.hypot(o.x - gx, o.y - gy) < 16) && Math.hypot(gx - x, gy - y) > 5) { march(g, group, gx, gy, { amove: on.some((o) => o.t === 'amove'), kind }); continue; } }
    begin(g, group, kind, { x, y }, { look: dirs.indexOf(Math.max(...dirs)) * EIGHTH });
  }
}
// March together, or each at his own speed.
export function pace(g, units, rush) { for (const u of units) if (soldier(u)) { if (rush) told(u).rush = 1; else if (u.vyuha) delete u.vyuha.rush; } }
// Lie in wait: they strike nobody until one of them is struck. (Nobody is hidden by it: the enemy sees them as ever.)
export function lie(g, units, on) { for (const u of units) if (soldier(u)) { if (on) told(u).lie = 1; else if (u.vyuha) delete u.vyuha.lie; } }
export const lying = (u) => !!(u.vyuha && u.vyuha.lie);
// A plain order of the player: the place in the ranks is forgotten.
export function fresh(units) { for (const u of units) if (u.vyuha) delete u.vyuha.rank; }

// ------------------------------------------------------------ guard
const NEAR = 4.5, LEASH = 8; // who comes so near to the guarded is struck; so far from it the guards go at most
// Stay with one of your own (a leader, a villager, a cart, a gun, a boat, a building) or at a spot: go where it goes, strike who strikes it or comes near, and come back to it.
export function guard(g, units, target) {
  units = units.filter((u) => soldier(u) && (!target.id || u.id !== target.id));
  if (!units.length) return;
  const ward = target.id ? target : null, big = ward && ward.kind === 'building';
  if (ward) ward.warded = 1;
  let r = ward ? (big ? Math.max(ward.w || ward.size, ward.h || ward.size) / 2 + 1 : ward.def.boat || units.some((u) => u.def.boat) ? ((ward.def.boat ? ward.def.long : ward.def.space) + Math.max(...units.map(longOf))) / 2 : ward.def.space + 0.75) : units.length > 1 ? 0.8 : 0, k = 0;
  const seq = [...units].sort((a, b) => gapOf(a) - gapOf(b) || a.id - b.id);
  while (k < seq.length) {
    const gap = longOf(seq[Math.min(seq.length - 1, k + 3)]) * (big ? 1.3 : 1.1), n = Math.min(seq.length - k, Math.max(1, Math.floor((TAU * r) / gap)));
    for (let i = 0; i < n; i++) { const u = seq[k + i]; u.order = { t: 'guard', a: (i / n) * TAU + r, r, x: target.x, y: target.y }; if (ward) u.order.id = ward.id; u.path = null; if (u.vyuha) delete u.vyuha.rank; }
    k += n; r += gap;
  }
}
const wardOf = (g, o) => (o.id ? g.byId.get(o.id) : null);
export function guardStep(g, u, o, dt) {
  const w = wardOf(g, o);
  if (o.id && (!w || w.dead || w.owner !== u.owner)) { // it is no more, or has gone inside: he stays where it was
    const b = o.id && g.active.find((e) => e.guests && e.guests.some((q) => q.id === o.id));
    if (!b) { u.order = null; u.path = null; return; }
    o.x = b.x; o.y = b.y;
  } else if (w) { o.x = w.x; o.y = w.y; }
  if ((u.scanT -= dt) <= 0) {
    u.scanT = 0.5;
    const t = u.def.heals ? null : threat(g, u, o, w);
    if (t) { u.order = { t: 'attack', id: t.id, resume: o }; u.path = null; return; }
  }
  const who = via(u); let px = o.x, py = o.y;
  for (const turnBy of [0, 0.5, -0.5, 1, -1, 1.6, -1.6, 2.4, -2.4, Math.PI]) { const x = o.x + Math.cos(o.a + turnBy) * o.r, y = o.y + Math.sin(o.a + turnBy) * o.r; if (g.map.passableAt(x, y, who)) { px = x; py = y; break; } }
  let a = aims.get(u); if (!a || a.band !== -1) { a = { band: -1 }; aims.set(u, a); }
  const d = Math.hypot(px - u.x, py - u.y), goes = !!(w && w.kind === 'unit' && (w.path || (w.order && w.order.t === 'form')));
  if (u.def.boat) { // a boat lies near enough, and steers ahead while its charge is under way
    if (a.rest && (goes ? d < 1 : d < 2.5)) { u.path = null; g.setAnim(u, 'idle'); return; }
    if (a.rest || !u.path || Math.hypot(a.x - px, a.y - py) > 0.8) { a.rest = false; a.x = px; a.y = py; g.pathTo(u, { x: px, y: py }); }
    g.setAnim(u, 'walk'); if (g.follow(u, dt)) { u.path = null; a.rest = true; if (!goes && w && w.def.boat) g.lookTo(u, w.dir); } return;
  }
  if (d < (a.rest && !goes ? 0.6 : 0.12)) { a.rest = true; u.path = null; g.setAnim(u, 'idle'); if (!goes && o.r > 0) g.face(u, Math.cos(o.a), Math.sin(o.a)); return; } // he looks outward
  a.rest = false; a.x = px; a.y = py; a.ang = undefined; a.moving = goes;
  reach(g, u, a, dt);
}
function threat(g, u, o, w) {
  if (lying(u) || u.def.walls) return null;
  const far = range(g.players[u.owner], u.def);
  if (w && w.hitBy) { const s = g.byId.get(w.hitBy.id); if (s && !s.dead && !s.fled && g.foe(s.owner, u.owner) && g.time - w.hitBy.at < 6 && Math.hypot(s.x - o.x, s.y - o.y) < LEASH + 4 + (u.def.projectile ? far : 0)) return s; }
  let best = null, low = 1e9;
  g.forUnitsNear(o.x, o.y, NEAR + 2, (v) => { if (!g.foe(v.owner, u.owner) || v.dead || v.fled || v.def.unarmed) return; const d = Math.hypot(v.x - o.x, v.y - o.y); if (d <= NEAR + (w && w.size ? w.size / 2 : 0) && d < low) { low = d; best = v; } });
  if (best) return best;
  const t = g.findEnemyNear(u, Math.max(far + 0.6, 1.6), true); // and whoever comes at the guard himself
  return t && !t.def.unarmed ? t : null;
}
// In a fight a guard does not run far: asked by doAttack. True: he has turned back to his post.
export function leash(g, u, o, t) {
  const q = o.resume, w = wardOf(g, q), x = w ? w.x : q.x, y = w ? w.y : q.y, far = range(g.players[u.owner], u.def);
  if (Math.hypot(u.x - x, u.y - y) <= LEASH + (w && w.size ? w.size / 2 : 0) && (t.kind !== 'unit' || Math.hypot(t.x - x, t.y - y) <= LEASH + 4 + (u.def.projectile ? far : 0))) return false;
  u.order = q; u.path = null; u.scanT = 1.5; return true;
}
// Somebody was struck: his guards hear of it, and those who lie in wait beside him rise.
export function struck(g, t, src) {
  if (t.warded) t.hitBy = { id: src.id, at: g.time };
  if (t.kind === 'unit' && lying(t)) g.forUnitsNear(t.x, t.y, 7, (v) => { if (v.owner === t.owner && lying(v) && Math.hypot(v.x - t.x, v.y - t.y) < 7) delete v.vyuha.lie; });
}
// Whom the chosen men guard, for the quiet mark on them: a list of entities and of spots { x, y }.
export function wardsOf(g, units) {
  const out = [], seen = new Set();
  for (const u of units) { let o = u.order; if (o && o.t === 'attack' && o.resume) o = o.resume; if (!o || o.t !== 'guard') continue; const k = o.id || `${Math.round(o.x * 2)},${Math.round(o.y * 2)}`; if (seen.has(k)) continue; seen.add(k); const w = wardOf(g, o); out.push(w && !w.dead ? w : { x: o.x, y: o.y, spot: true }); }
  return out;
}

// ------------------------------------------------------------ patrol
// Between the points, to and fro, fighting what they meet. With a formation as one body.
export function patrol(g, units, pts, add) {
  units = units.filter(soldier); if (!units.length || !pts.length) return;
  fresh(units);
  if (add && units.every((u) => roundOf(g, u))) { for (const r of new Set(units.map((u) => roundOf(g, u)))) r.pts.splice(r.pts.length - 1, 0, ...pts.map((p) => ({ x: p.x, y: p.y }))); return; } // one more point on the round, before they come home
  const n = units.length, here = { x: units.reduce((s, u) => s + u.x, 0) / n, y: units.reduce((s, u) => s + u.y, 0) / n }, all = [...pts, here];
  const b = march(g, units, all[0].x, all[0].y, { amove: true });
  if (b) { b.round = { pts: all, i: 0 }; return; }
  const troop = ++bodies(g).n; // they turn back together
  for (const u of units) { let o = u.order; if (o && o.t === 'attack' && o.resume) o = o.resume; if (o && o.t === 'amove') o.round = { pts: all.map((p) => ({ x: p.x, y: p.y })), i: 0, troop }; }
}
const roundOf = (g, u) => { const b = bodyOf(g, u); if (b) return b.round || null; let o = u.order; if (o && o.t === 'attack' && o.resume) o = o.resume; return (o && o.round) || null; };
// At the end of a stretch: on to the next point. Asked by the 'amove' of js/game.js. True: he goes on.
export function roundNext(g, u, o) {
  const r = o.round; if (!r || r.pts.length < 2) return false;
  if (r.troop && (r.w = (r.w || 0) + 0.5) < 6 && g.active.some((v) => { if (v === u || v.dead || v.owner !== u.owner || v.kind !== 'unit') return false; let q = v.order; if (q && q.t === 'attack' && q.resume) q = q.resume; return !!(q && q.round && q.round.troop === r.troop && q.round.i === r.i && Math.hypot(v.x - q.x, v.y - q.y) > 3.5); })) { o.hold = 0.5; return true; } // he waits a moment for those who are still coming
  r.w = 0; r.i = (r.i + 1) % r.pts.length; const p = r.pts[r.i];
  o.x = p.x + ((u.id * 7) % 5 - 2) * 0.45; o.y = p.y + ((u.id * 3) % 5 - 2) * 0.45; delete o.look; u.path = null; o.hold = 0;
  if (!g.map.passableAt(o.x, o.y, via(u))) { o.x = p.x; o.y = p.y; }
  return true;
}
export function patrolOf(g, units) { for (const u of units) { const r = roundOf(g, u); if (r) return r.pts; } return null; }

// ------------------------------------------------------------ back to the ranks
// Where a leader of theirs stands within reach of the banner, soldiers who have left their place in the ranks for a fight go back to it by themselves. True: he has set out.
const BANNER = 10;
export function toRank(g, u) {
  const r = u.vyuha.rank, d = Math.hypot(u.x - r.x, u.y - r.y);
  if (d < 0.45) { r.tried = 0; return false; }
  if (d > 14 || u.def.hero) { delete u.vyuha.rank; return false; }
  let chief = false; g.forUnitsNear(r.x, r.y, BANNER, (v) => { if (v.owner === u.owner && v.def.hero && !v.dead && Math.hypot(v.x - r.x, v.y - r.y) <= BANNER) chief = true; });
  if (!chief) return false;
  if ((r.tried = (r.tried || 0) + 1) > 4) { delete u.vyuha.rank; return false; } // somebody else stands there now
  u.order = { t: 'move', x: r.x, y: r.y, look: r.look, auto: true }; u.path = null; return true;
}
// New soldiers of a building whose gathering point was set on one of the player's own people go to him and stay with him.
export function joins(g, u, t) { if (!t || t.dead || t.kind !== 'unit' || t.owner !== u.owner || !soldier(u) || t.id === u.id) return false; guard(g, [u], t); return true; }
