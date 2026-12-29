// Great siege machines (the owner: "they are supposed to look big and good like age of empires"). When the new, large picture of a machine is in the manifest, its body in the rules grows with it: more room, a broader way, a ring and a
// health bar of its own size. As long as the old picture is there nothing changes. The rules also run without a browser (node): there every machine is small until bigsiege() is called.
//   bigsiege(man)   sizes from the list of pictures, assets/sprites/manifest.json; called by js/sprites.js before the first match. Called again with another list it begins from the old sizes anew.
//   UNITS[k].great  it is one of them. hub: how far from its middle a shot leaves it: its old radius, so that the larger body does not shoot farther
//   way(u)          the number with which it looks for its way (js/map.js): it keeps clear of walls and trees, goes round a lane that is too narrow, and squeezes through one only when the way round is far longer. So it is never stuck.
//   shove, turned   no two inside each other; it turns step by step
import { UNITS } from './data.js';
import { via } from './boats.js';
import { togo } from './orders.js';

const FROM = { ram: 240, siegegun: 240 }, WIDE = 290, BOTH = 520; // sheet pixels, standing: from this width on it is a great one; or width and height together. The two in FROM never had a small picture of their own
const old = new Map(); // the sizes as they stand in js/data.js

// How broad and how high the picture is where the machine stands still, the largest of the eight directions.
export function stands(m) {
  if (!m || !m.frames || !m.anims || !m.anims.idle) return [0, 0];
  const row = m.frames.length / m.dirs.length, [from, n] = m.anims.idle; let w = 0, h = 0;
  for (let d = 0; d < m.dirs.length; d++) for (let k = 0; k < n; k++) { const f = m.frames[d * row + from + k]; if (f) { w = Math.max(w, f[2]); h = Math.max(h, f[3]); } }
  return [w * 2 / (m.pixel || 2), h * 2 / (m.pixel || 2)];
}
export function bigsiege(man) {
  for (const [k, d] of Object.entries(UNITS)) {
    if (d.cls !== 'gun') continue; const was = old.get(k) || { radius: d.radius, space: d.space }; old.set(k, was);
    d.radius = was.radius; d.space = was.space; delete d.great; delete d.hub; delete d.wide;
    const own = man.units[k], [w, h] = stands(own || man.units[d.art]); if (!(w >= WIDE || w + h >= BOTH || (own && w >= FROM[k]))) continue;
    d.great = true; d.wide = w / 2; if (own && !own.top && !own.ay) own.top = h / 2 - 16; /* where its health bar floats */ d.radius = Math.round(Math.max(1, Math.min(1.35, w / 256)) * 100) / 100; d.space = Math.round(d.radius * 104) / 100; if (d.projectile) d.hub = was.radius;
  }
}
export const way = (u) => via(u) + (u.def.great ? 50 : 0);
export const hub = (d) => d.hub ?? d.radius ?? 0;
// Room for it to stand at x, y: free ground on all sides.
export const roomy = (g, u, x, y) => !u.def.great || g.map.room(Math.floor(x), Math.floor(y), via(u)) > 1;

// An enemy on foot or on horseback who walks into its body goes round it, as its own men do; who fights stands where he stands.
export const walksInto = (u, v) => !!u.def.great !== !!v.def.great && (u.def.great ? v : u).anim === 'walk';
// How far it still has to go; asked anew three times a second.
function left(g, u) {
  if (u.togo && Math.abs(g.time - u.togo[0]) < 0.3) return u.togo[1]; let n = togo(g, u);
  if (n === null) { n = 0; let x = u.x, y = u.y; for (let k = u.pathI || 0; u.path && k < u.path.length; k++) { const p = u.path[k]; n += Math.hypot(p.x - x, p.y - y); x = p.x; y = p.y; } }
  u.togo = [g.time, n]; return n;
}
// One of the two is a great machine, both of one side. dx, dy: from u to v, d: how far. A man makes way for a machine, never the other way about; of two machines the one that still has the longer way.
// Who stands holds his ground, but nobody stands in a gate. The push is only noted here (wx, wy), as that between enemies in js/game.js.
export function shove(g, u, v, dx, dy, d) {
  const min = (u.def.radius + v.def.radius) * 0.94; if (d >= min) return;
  if (d < 0.001) { dx = Math.cos(u.id * 2.4); dy = Math.sin(u.id * 2.4); d = 1; }
  let wu, wv; const goes = (w) => !!w.path || w.anim === 'walk' || (!!w.order && w.order.t === 'form');
  if (!u.def.great || !v.def.great) { wu = u.def.great ? 0 : 1; wv = 1 - wu; }
  else if (goes(u) !== goes(v)) { const s = goes(u) ? v : u, k = g.gateAt(Math.floor(s.x), Math.floor(s.y)) ? 1 : s.swing || s.machine || s.firm ? 0 : 0.3; wu = goes(u) ? 1 - k : k; wv = 1 - wu; }
  else if (!goes(u)) wu = wv = 0.5;
  else {
    const first = left(g, u) <= left(g, v); // the shorter way goes first: so among many there is always one whom nobody holds up
    const deep = Math.max(0, Math.min(1, (0.95 - d / min) * 4)); wu = first ? deep : 1; wv = first ? 1 : deep; const w = first ? v : u; // deep: the other has no room to give way: then the first one is held up too
    if (!(w.waits > g.time)) w.waits = g.time + 0.25; w.jam = g.time; if (deep) (first ? u : v).jam = g.time; // jam: when another machine last held it up
  }
  const push = (min - d) * 0.5, x = (dx / d) * push, y = (dy / d) * push;
  if (wu) { u.wx -= x * wu; u.wy -= y * wu; u.shoved = u.def.great ? 0.05 : 0.1; } if (wv) { v.wx += x * wv; v.wy += y * wv; v.shoved = v.def.great ? 0.05 : 0.1; }
}

// It does not spring round like a man: an eighth of a turn at a time. shown: how it looked before this step.
const EIGHTH = 0.14; // seconds
export function turned(g, u, shown) {
  if (u.heading === undefined || u.dir !== shown) u.heading = u.dir; else if (u.faced !== undefined && u.faced !== shown) u.heading = shown; // the battle has turned it by its own hand
  let d = (u.heading - shown + 8) % 8; if (d > 4) d -= 8; u.dir = shown;
  if (d && !(u.turnT > g.time)) { u.dir = (shown + Math.sign(d) + 8) % 8; u.turnT = g.time + EIGHTH; }
  u.faced = u.dir;
}
// Does it look at its target yet? Before that it does not strike or fire.
export const looks = (u) => !u.def.great || u.faced === undefined || u.dir === u.faced;
