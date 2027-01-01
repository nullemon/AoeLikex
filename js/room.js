// Room between people of one side. Nobody is pushed by his own: who walks steers a little to the side round the others and may brush past them, who stands keeps his place,
// who arrives takes a free place beside those who stand there already, and of two who stand on nearly the same point the later one takes one quiet step on his own feet.
// Fields of a unit: place {x, y}: the ground he walks to and has taken for himself; aside {x, y, t, dir}: a step aside (t: the kind of order he had, dir: how he looked);
// since: when he last walked; veer: how much he steers to the side, -1 to 1; ease: how much he slows down behind another, 0 to 0.85 (a rider less: at most 0.065 tiles in a step); calm: not before this time another step.
import { via } from './boats.js';
import { roomy } from './bigsiege.js';

const OPEN = 5, NEAR = 1.6; // so many tiles before the goal he sees that somebody stands there; here at the latest he chooses his place
const SNUG = 0.84; // in a crowd they stand by so much closer than in the rows of a formation, for a crowd always leaves holes
const walks = (u) => u.anim === 'walk';

// How far u and v stand apart when both are at rest.
const apart = (g, u, v) => { const G = g.constructor; return (u.def.cls === 'villager' && v.def.cls === 'villager' ? (u.def.space + v.def.space) * 0.8 : G.roomOf(u.def) + G.roomOf(v.def)) * (u.def.hero || v.def.hero ? G.air : 1); };

// The ground that is taken within `far` of (x, y), as u sees it: where somebody of his own stands or is going to stand, and where an enemy stands. A list of [x, y, how near he may come].
function taken(g, u, x, y, far) {
  const list = [];
  g.forUnitsNear(x, y, far + OPEN + 1, (v) => {
    if (v === u || v.dead || v.def.boat) return; const w = walks(v) ? v.place : v; if (!w) return;
    const r = v.owner !== u.owner ? (u.def.radius + v.def.radius) * 0.9 : apart(g, u, v) * SNUG; if (Math.abs(w.x - x) < far + r && Math.abs(w.y - y) < far + r) list.push([w.x, w.y, r]);
  });
  return list;
}
const open = (list, x, y, part) => { for (const [a, b, r] of list) { const dx = a - x, dy = b - y; if (dx * dx + dy * dy < r * r * part * part) return false; } return true; };
export const free = (g, u, x, y, part = 1) => open(taken(g, u, x, y, 0), x, y, part);
// Places round a point, half a man's room from each other: [how far from the middle, x, y], the nearest first. So a crowd round one point stands close and leaves no holes.
const COMB = []; for (let j = -20; j <= 20; j++) for (let i = -20; i <= 20; i++) { const x = (i + (j & 1) / 2) / 2, y = j * 0.433, r = Math.hypot(x, y); if (r < 8.6) COMB.push([r, x, y]); } COMB.sort((a, b) => a[0] - b[0]);
// The free ground nearest to (x, y), rather on the side he comes from. fits(x, y): only there. Gives { x, y } or null.
export function beside(g, u, x, y, far = u.def.great ? 14 : 6, fits = null) {
  const who = via(u), gap = Math.max(0.3, apart(g, u, u) * SNUG), list = taken(g, u, x, y, far);
  for (const part of [1, 0.75]) {
    let best = null, low = 1e9; // a great machine: only where its whole body has room
    for (const [r, cx, cy] of COMB) {
      if (r * gap > far || r * gap >= low) break; const px = x + cx * gap, py = y + cy * gap, c = r * gap + Math.hypot(px - u.x, py - u.y) * 0.05;
      if (c < low && open(list, px, py, part) && g.map.passableAt(px, py, who) && (!fits || fits(px, py)) && roomy(g, u, px, py) && !g.gateAt(Math.floor(px), Math.floor(py)) && g.map.lineClear(x, y, px, py, who)) { low = c; best = { x: px, y: py }; }
    }
    if (best) return best;
  }
  return null;
}

// On the last stretch of a way: is the place he was sent to taken, he walks to a free one beside it instead.
export function arrive(g, u, far) {
  const o = u.order; if (u.place || far > OPEN || !o || (o.t !== 'move' && o.t !== 'amove') || o.then || o.round) return;
  if (far > NEAR && (Math.floor(g.time * 30) + u.id) % 8) return;
  const end = u.path[u.path.length - 1]; if (free(g, u, end.x, end.y, 0.9)) { if (far <= NEAR) u.place = { x: end.x, y: end.y }; return; }
  let p = beside(g, u, end.x, end.y); if (p && far < Math.hypot(p.x - end.x, p.y - end.y) && free(g, u, u.x, u.y) && g.map.passableAt(u.x, u.y, via(u))) p = { x: u.x, y: u.y }; // where he is now is as good: he does not go round the crowd for it. Not if a house was begun on that ground: he would stand in its wall for ever
  if (!p) { if (far <= NEAR) u.place = { x: end.x, y: end.y }; return; }
  if (g.map.lineClear(u.x, u.y, p.x, p.y, via(u))) { u.path[u.path.length - 1] = { ...p }; u.goal = { ...p }; } else g.pathTo(u, { ...p });
  u.place = p;
}

// He has come to a tree, a rock or a building and can work: true, as soon as he stands on ground of his own there. Until then he walks on to it.
export function atWork(g, u, o, t, dt, rows = 1, reach = 0.48) {
  if (o.at === t.id) return true;
  if (o.spot && o.spot.of !== t.id) o.spot = null;
  if (!o.spot) { o.spot = free(g, u, u.x, u.y) ? null : round(g, u, t, rows, reach); if (!o.spot) { o.at = t.id; return true; } g.pathTo(u, { ...o.spot }); if (u.short) { o.spot = null; o.at = t.id; return true; } u.place = { ...o.spot }; }
  if (!g.walk(u, dt, o.spot)) return false;
  o.spot = null; o.at = t.id; return true;
}
// Free ground round a thing, near enough to work at it: the shortest way round from where he is. rows: with so many rows behind each other, for soldiers who break a house; the first that has room is taken.
function round(g, u, t, rows, reach) {
  const who = via(u), wide = (t.w || t.size || 1) / 2, high = (t.h || t.size || 1) / 2, first = Math.max(0.36, rows > 1 ? u.def.radius : 0), step = apart(g, u, u) * SNUG, list = taken(g, u, t.x, t.y, Math.max(wide, high) + first + step * (rows - 1)); let best = null, low = 1e9;
  for (const part of rows > 1 ? [1, 0.75, 0.5] : [1, 0.75]) for (let row = 0; row < rows; row++) {
    const w = wide + first + row * step, h = high + first + row * step, all = 4 * (w + h);
    for (let s = 0, n = Math.ceil(all / 0.18); s < n; s++) {
      let k = (s / n) * all, x, y; if (k < 2 * w) { x = k - w; y = -h; } else if ((k -= 2 * w) < 2 * h) { x = w; y = k - h; } else if ((k -= 2 * h) < 2 * w) { x = w - k; y = h; } else { x = -w; y = h - (k - 2 * w); }
      x += t.x; y += t.y; const c = Math.hypot(x - u.x, y - u.y); if (c < low && g.map.passableAt(x, y, who) && g.dist({ ...u, x, y }, t) <= reach && open(list, x, y, part)) { low = c; best = { x, y, of: t.id }; }
    }
    if (best) return best;
  }
  return null;
}

// Two of one side who stand nearer than their bodies allow: which of them, if any, is to step aside?
export function crowded(g, u, v, d) {
  const great = u.def.great || v.def.great, heavy = u.machine || v.machine, fights = (w) => w.swing || w.anim === 'attack' || w.anim === 'guard', part = great ? 0.7 : heavy ? 0.3 : fights(u) || fights(v) ? 0.2 : u.firm && v.firm ? 0.45 : 0.7; // who fights leaves his place only if two are really on one point
  if (d >= apart(g, u, v) * part) return null;
  const a = u.since || 0, b = v.since || 0; let w = !!u.def.great !== !!v.def.great ? (u.def.great ? v : u) : a > b || (a === b && u.id > v.id) ? u : v; // a man makes way for a great machine
  if (w.machine || (w.firm && !(u.firm && v.firm))) w = w === u ? v : u; // who holds his ground does not leave it for others
  return w.machine || w.aside || w.swing || w.calm > g.time ? null : w;
}
// The later of the two looks for free ground next to him, from which he can go on with what he does, and walks there.
export function stepAside(g, u) {
  const o = u.order, t = o && o.id && g.byId.get(o.id), d = t && g.dist(u, t), work = t && (o.t === 'gather' || o.t === 'build');
  const p = beside(g, u, u.x, u.y, Math.max(2.2, u.def.space * 2.6), t && (work || o.t === 'attack') ? (x, y) => g.dist({ ...u, x, y }, t) <= Math.max(d, work ? 0.48 : 0) : null);
  u.calm = g.time + (p ? 1.5 : 3); if (!p) return;
  u.aside = { x: p.x, y: p.y, t: o ? o.t : '', dir: u.dir }; u.place = p;
}
// Where a house has just come down it burns: whoever stands in it with nothing to do walks out of it to the nearest free ground. Nobody is held up by it, and nobody is shut in: it can be walked over as before.
const HOT = 20; // seconds
export function outOf(g, r) {
  if (r.t > HOT) return; const w = (r.w || r.size) / 2, h = (r.h || r.size) / 2, inside = (x, y, by) => Math.abs(x - r.x) < w + by && Math.abs(y - r.y) < h + by;
  g.forUnitsNear(r.x, r.y, Math.max(w, h) + 1, (u) => {
    if (u.dead || u.def.boat || u.aside || u.path || u.order || u.firm || u.swing || u.calm > g.time || !inside(u.x, u.y, 0)) return;
    const p = beside(g, u, u.x, u.y, Math.max(w, h) + 2.5, (x, y) => !inside(x, y, 0.25) && !g.ruins.some((q) => q !== r && q.t < HOT && Math.abs(x - q.x) < (q.w || q.size) / 2 && Math.abs(y - q.y) < (q.h || q.size) / 2)); u.calm = g.time + (p ? 1.5 : 3); if (!p) return;
    u.aside = { x: p.x, y: p.y, t: '', dir: u.dir }; u.place = p;
  });
}
// One moment of that step. False when it is over, or he has something else to do.
export function stepOn(g, u, dt) {
  const s = u.aside, dx = s.x - u.x, dy = s.y - u.y, d = Math.hypot(dx, dy), go = g.quick(u) * dt;
  if (u.path || (u.order ? u.order.t : '') !== s.t || !g.map.passableAt(s.x, s.y, via(u))) { u.aside = null; return false; }
  g.setAnim(u, 'walk'); g.face(u, dx, dy);
  if (d > go) { u.x += (dx / d) * go; u.y += (dy / d) * go; return true; }
  u.x = s.x; u.y = s.y; u.dir = s.dir; u.aside = null; const r = u.vyuha && u.vyuha.rank; if (r && Math.hypot(r.x - u.x, r.y - u.y) < 2) { r.x = u.x; r.y = u.y; } // his place in the ranks is here now
  return true;
}

// Who walks and has somebody of his own before or beside him steers to the other side; behind somebody who goes the same way he falls back a little. Added up in bend and slack.
export function steer(u, v, dx, dy, d, sum) {
  const mx = u.x - u.px, my = u.y - u.py, on = dx * mx + dy * my; if (on < 0 && d > 0.12) return; // behind him
  const l = Math.sqrt(mx * mx + my * my); if (l < 0.002) return; const lat = (mx * dy - my * dx) / l, off = Math.abs(lat); if (off >= sum * (u.def.great || v.def.great ? 0.95 : 0.75)) return;
  const along = on / l, wx = v.x - v.px, wy = v.y - v.py, same = v.anim === 'walk' && mx * wx + my * wy > 0.5 * l * Math.sqrt(wx * wx + wy * wy), need = sum * (u.def.great || v.def.great ? 0.95 : same ? 0.75 : 0.55); if (off >= need) return; // who marches the same way keeps a little more room than who only passes by
  u.bend += (off < 0.03 ? (same && u.id < v.id ? -1 : 1) : lat > 0 ? -1 : 1) * (1 - off / need) * (1 - Math.max(0, along) / sum);
  if (same && d < need && (along > 0.03 || (along > -0.03 && u.id > v.id))) u.slack = Math.max(u.slack, 1 - d / need);
}
// And so he goes: never backwards, never faster, and straight on over the last piece to his place.
export function veer(g, u) {
  const mx = u.x - u.px, my = u.y - u.py, l = Math.hypot(mx, my), w = u.path && u.pathI === u.path.length - 1 ? u.path[u.pathI] : u.aside; if (l < 0.002 || l > 0.4) return;
  let turn = Math.max(-1, Math.min(1, u.bend * 1.6)); if (w && Math.hypot(w.x - u.x, w.y - u.y) < 0.7) turn = 0;
  u.veer = (u.veer || 0) * 0.86 + turn * 0.14; u.ease = (u.ease || 0) * 0.75 + Math.min(0.85, u.slack * 1.6) * 0.25; if (Math.abs(u.veer) < 0.02 && u.ease < 0.02) { if (!u.bend && !u.slack) u.veer = u.ease = 0; return; }
  const s = u.veer * 0.55, k = Math.min(u.ease, 0.065 / l), who = via(u), x = u.x - my * s - mx * k, y = u.y + mx * s - my * k; if (g.map.passableAt(x, y, who)) { u.x = x; u.y = y; } else u.veer = 0;
}
