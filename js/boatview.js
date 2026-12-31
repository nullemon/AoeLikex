// How boats look: a boat that goes down, its men in the water, and the ring round a chosen one. js/render.js asks for it; how boats behave is in js/boats.js.
import { UNITS } from './data.js';
import { toScreen } from './render.js';
import { off, swam } from './boats.js';
import { sheetOf } from './fx.js';

const SINK = 2.4, REST = 0.8, PACE = 0.75, DRIFT = 44; // seconds until a boat is under water, and until its last ripples are gone; tiles a second of a swimmer; seconds for which its planks drift
const last = new WeakMap(); // the direction each boat had in the picture before

// Under the boats: only the drops of oars and shots. No wake: the owner had the white arms behind the boats taken out (30 December).
export function wakes(R, ctx, game) { drops(R, ctx, game); }

// The boat itself. With men on board it shows them (the sheet <type>_laden, where there is one). Coming round to another direction it never jumps: where the pictures between the
// eight directions exist (<type>_h, for the boats most used) the one between is shown for a moment; where not, the new picture comes up through the old one.
// The pictures of a boat that is lost: her own, or those of the boat whose pictures she borrows (War Boat, Galbat and Ghurab of the Boat Yard); a boat whose sails were furled breaks with furled sails (<type>_lost_furled).
const rigs = new WeakMap(), rig = (game) => rigs.get(game) || rigs.set(game, new Map()).get(game); // per match: whether each boat's sails were furled when she was last seen
const lostKin = (U, type) => (U[type + '_lost'] ? type : (UNITS[type] || {}).art || type), lostName = (U, type, furled) => { const k = lostKin(U, type) + '_lost'; return furled && U[k + '_furled'] ? k + '_furled' : k; };
const isFurled = (U, e) => e.anim === 'idle' || (e.anim !== 'walk' && ((e.def.art || e.type) === 'galbat' || e.animT >= (((U[e.type] || {}).times || {}).attack || 0.55))); // as her pictures show her: a galbat fights with her sail furled, the others only lie with theirs furled, also between two shots
const TURN = 0.26, between = (a, b) => ((b - a + 8) % 8 === 1 ? a : (a - b + 8) % 8 === 1 ? b : -1);
export function hull(R, ctx, game, e) { // rocking after a shot: js/moments.js
  const w = R.more.lean(e); if (!w) return afloat(R, ctx, game, e);
  ctx.save(); ctx.translate(e.sx + w.x, e.sy + w.y); ctx.transform(1, w.pitch, w.roll, 1, 0, 0); ctx.translate(-e.sx, -e.sy); const f = afloat(R, ctx, game, e); ctx.restore(); return f;
}
function afloat(R, ctx, game, e) {
  const S = R.sprites, U = S.man.units, plain = e.anim === 'walk' || e.anim === 'idle', furled = isFurled(U, e), lost = lostName(U, e.type, furled), ready = rig(game).set(e.id, furled) && e.hp < e.maxHp * 0.7 && U[lost] && S.need(lost) /* send for it now, so that it is ready */, own = U[e.type + '_laden'] || U[e.type + '_hurt'] || !e.def.art ? e.type : e.def.art, more = (k) => plain && U[own + k] && S.there(own + k) && own + k;
  const hurt = e.hp < e.maxHp / 2 && more('_hurt'), laden = !hurt && ((e.guests && e.guests.length) || (e.carry && e.carry.n >= e.def.holds / 2)) && more('_laden'), kin = own, face = hurt || laden || e.type; // under half its health: torn sail, broken boards (<type>_hurt, where there is one)
  let q = last.get(e); if (!q) last.set(e, (q = {})); if (q.dir === undefined) q.dir = e.dir;
  if (q.dir !== e.dir) { q.from = q.dir; q.dir = e.dir; q.at = game.time; }
  const pic = (type, dir) => S.unitFrame(type, e.owner, dir, e.anim, e.animT, game.speedOf(e), e, game.time), since = q.from === undefined ? 9 : game.time - q.at, f = pic(face, e.dir);
  if (since >= 0 && since < TURN && plain) {
    const k = between(q.from, e.dir), mid = !laden && !hurt && k >= 0 && U[kin + '_h'] && S.there(kin + '_h') && pic(kin + '_h', k);
    if (mid) { R.blit(ctx, mid, e.sx, e.sy); return f; }
    const old = pic(face, q.from), p = since / TURN; if (old) { R.blit(ctx, old, e.sx, e.sy); ctx.globalAlpha = p * p * (3 - 2 * p); R.blit(ctx, f, e.sx, e.sy); ctx.globalAlpha = 1; return f; }
  }
  R.blit(ctx, f, e.sx, e.sy); return f;
}

const WADE = 0.9; // the last seconds of a swimmer: he finds ground and wades out
const man = (R, ctx, owner, dir, t, id, sx, sy, left = 9) => { const m = R.sprites.man.units.swimmer, wade = left < WADE && m && m.anims.land, f = m && R.sprites.unitFrame('swimmer', owner, dir, wade ? 'land' : 'walk', wade ? 1 - left / WADE : t, PACE, { id }); if (f) R.blit(ctx, f, sx, sy); };
// A soldier who swims ashore from a boat that was lost.
export const swimmer = (R, ctx, e, time) => man(R, ctx, e.owner, e.dir, time, e.id, e.sx, e.sy, Math.hypot(e.swim.x - e.x, e.swim.y - e.y) / PACE);

// What is left of a boat: it goes down, and its crew swim to the bank.
export function goingDown(R, ctx, game, c) {
  const [sx, sy] = toScreen(c.x, c.y), junk = sheetOf('flotsam');
  let q = last.get(c); if (!q) last.set(c, (q = {})); const S = R.sprites, U = S.man.units;
  if (!q.name) { const was = rig(game).get(c.id), f = was === undefined ? lostKin(U, c.type) === 'galbat' : was, a = lostName(U, c.type, f), b = lostName(U, c.type, !f); q.furled = U[a] && !S.there(a) && U[b] && S.there(b) ? !f : f; q.name = lostName(U, c.type, q.furled); } // chosen once; the other one only if hers has not come yet
  const broken = R.more.lost(ctx, c, sx, sy, q.name, q.furled), from = broken ? 2.9 : SINK - 0.6;
  if (junk && c.t > from && c.t < DRIFT) for (let n = 0, m = UNITS[c.type].long > 5 ? 3 : 2, a = (c.dir * Math.PI) / 4; n < m; n++) { const k = (c.id + n) % junk.n, q = 1 / junk.pixel, go = (n - (m - 1) / 2) * (1.1 + 0.6 * (1 - Math.exp(-c.t / 14))), ox = (Math.cos(a) - Math.sin(a)) * go * 32 + c.t * 0.35, oy = (Math.cos(a) + Math.sin(a)) * go * 16 + (n % 2 ? 5 : -2); ctx.globalAlpha = Math.min(1, (c.t - from) / 1.2, (DRIFT - c.t) / 6); ctx.drawImage(junk.img, (k % junk.cols) * junk.w, Math.floor(k / junk.cols) * junk.h, junk.w, junk.h, Math.round((sx + ox - junk.ax * q) * 2) / 2, Math.round((sy + oy - junk.ay * q + Math.sin(c.t * 1.3 + c.id + n * 2) * 1.2) * 2) / 2, junk.w * q, junk.h * q); ctx.globalAlpha = 1; } // what is left drifts for a while: planks, a mat, shields; nobody
  if (!broken && c.t < SINK + REST) { const f = R.sprites.unitFrame(c.type, c.owner, c.dir, 'die', (Math.min(c.t, SINK) / SINK) * 0.499, undefined, c); ctx.globalAlpha = c.t < SINK ? 1 : 1 - (c.t - SINK) / REST; R.blit(ctx, f, sx, sy); ctx.globalAlpha = 1; }
  if (c.t > SINK && !q.shut && surges()) { q.shut = 1; if (c.t < SINK + 1) for (const s of [1, -1]) { const far = UNITS[c.type].long * 0.27 * s, a = (c.dir * Math.PI) / 4; cast('lather', c.x + Math.cos(a) * far, c.y + Math.sin(a) * far, game.time + (s > 0 ? 0 : 0.2), 0.75, s > 0 ? 0 : 1); } } // the water closes over her: foam that lies on it, never a white cloud inside the hull
  for (let k = 0; c.swim && k < c.swim.length; k++) { const p = swam(c, k, c.t); if (!p || !game.visibleAt(p.x, p.y)) continue; const [x, y] = toScreen(p.x, p.y); man(R, ctx, c.owner, p.dir, c.t, k, x, y, p.left); }
}
export const downFor = 45; // seconds after which nobody is in the water any more

// A long ring round the hull, in steps of whole pixels like the others.
export function hoop(R, ctx, e, color, alpha = 1) {
  const a = (e.dir * Math.PI) / 4, c = Math.cos(a), s = Math.sin(a), l = e.def.long / 2 + 0.25, b = e.def.beam / 2 + 0.3, n = 72;
  ctx.globalAlpha = alpha;
  for (const [tone, dy, w] of [['rgba(12,16,14,0.55)', 1, 2], [color, 0, 1.5]]) {
    ctx.strokeStyle = tone; ctx.lineWidth = w; ctx.beginPath();
    for (let k = 0; k <= n; k++) { const t = (k / n) * 2 * Math.PI, u = Math.cos(t) * l, v = Math.sin(t) * b, x = u * c - v * s, y = u * s + v * c, [ox, oy] = toScreen(x, y), px = Math.round((e.sx + ox) * 2) / 2, py = Math.round((e.sy + oy) * 2) / 2 + dy; if (k) ctx.lineTo(px, py); else ctx.moveTo(px, py); }
    ctx.stroke();
  }
  ctx.globalAlpha = 1;
}
// Is the point x, y (tiles) on the boat? For choosing with the mouse: the hull, or the men and sails above it.
export const touches = (e, x, y, room) => off(e, x, y) < room || off(e, x + 0.45, y + 0.45) < room;

// Water that is struck (effects/surge, tools/blender/surge.py): torn sheets that rise from the waterline and fall back (fan), the crown and jet of a ball (jet), and the foam that lies
// on the water for two seconds more and thins out (lather). It is laid on the water before the boats are drawn: so it never stands before a sail or before men, and never inside a hull.
// Only the sheets on the side of a hull that one sees (front) are drawn over it, and they are kept so low (LOW) that they end below the gunwale.
const falls = [], MOST = 60, LOW = 0.5, LONG = { fan: 0.74, jet: 0.78, lather: 2.1 }, pickBy = (x, y, n) => Math.floor(Math.abs(Math.sin(x * 12.9 + y * 78.2) * 4375.5) % 1 * n); // which of the pictures: by the place, not by chance
const cast = (kind, x, y, t, size = 1, v = 0, front = false) => { if (falls.length < MOST) falls.push({ kind, x, y, t, size, v, front }); };
export const surges = () => { const s = sheetOf('surge'); return !!(s && s.sets); }; // have the pictures come?
// A ball strikes the water.
export function splash(x, y, time, size = 1) { cast('jet', x, y, time, size, pickBy(x, y, 2)); cast('lather', x, y, time + 0.12, size * 0.72, pickBy(y, x, 2)); }
// The side of a hull is thrown against the water: sheets along `long` tiles of the waterline that runs in the direction a (radians) through x, y. k: how hard, 1 for a boat that is struck; front: see above.
export function surge(x, y, a, long, time, k = 1, front = false) {
  const n = Math.max(1, Math.round(long / (front ? 0.36 : 0.75))), c = Math.cos(a), s = Math.sin(a), right = Math.sign(c - s) || 1; // right: which way along the line lies to the right of the picture
  for (let i = 0; i < n; i++) { const u = n > 1 ? i / (n - 1) - 0.5 : 0, side = u * right, v = n < 2 || Math.abs(side) < 0.2 ? 1 : side < 0 ? (i % 2 ? 3 : 0) : i % 2 ? 4 : 2; cast('fan', x + c * u * long, y + s * u * long, time - 0.05 + Math.abs(u) * 0.12, (front ? Math.min(LOW, k) * (0.68 + 0.32 * Math.abs(Math.sin(i * 2.4 + x))) : k) * (1 - Math.abs(u) * 0.45), v, front); }
  for (let i = 0, m = long > 1.6 ? 2 : 1; i < m; i++) { const u = m > 1 ? i - 0.5 : 0; cast('lather', x + c * u * long * 0.7, y + s * u * long * 0.7, time + 0.16 + i * 0.07, k * 0.95, i); }
}
// A boat breaks (js/moments.js, lost): the water leaps up on both sides of her, and foam is left where she goes down.
export function broken(c, time, k = 1) { for (const s of [1, -1]) flank(c, s, 0, UNITS[c.type].long * 0.45, time + (s > 0 ? 0 : 0.06), k); }
// The water along one side of a hull (s: 1 or -1), l tiles before its middle.
export function flank(e, s, l, long, time, k = 1) { const d = UNITS[e.type], a = e.dir * Math.PI / 4, c = Math.cos(a), n = Math.sin(a), front = (c - n) * s > 0.3, w = s * d.beam * (front ? 0.53 : 0.34) /* the hull hides its waterline on the far side */; surge(e.x + c * l - n * w, e.y + n * l + c * w, a, long, time, k, front); }
// A bow drives into the side of another boat: the water is squeezed out on both sides of the stem and along the side that is struck.
export function rammed(u, e, time, k = 1) { for (const s of [1, -1]) flank(u, s, UNITS[u.type].long * 0.27, 1.6, time, k * 1.35); const a = e.dir * Math.PI / 4, c = Math.cos(a), n = Math.sin(a), s = (u.y - e.y) * c - (u.x - e.x) * n > 0 ? 1 : -1; flank(e, s, 0, 2.6, time + 0.05, k * 1.15); }
function paint(ctx, s, d, time, x, y) {
  const [first, n] = s.sets[d.kind], at = (time - d.t) / LONG[d.kind] * n, i = Math.min(n - 1, Math.floor(at)), q = d.size / s.pixel, one = first + d.v * n + i, g = d.kind === 'lather' ? at - i : 0;
  const put = (f, alpha) => { ctx.globalAlpha = alpha; ctx.drawImage(s.img, f[0], f[1], f[2], f[3], x - f[4] * q, y - f[5] * q, f[2] * q, f[3] * q); };
  put(s.frames[one], 1 - g); if (g > 0.02 && i < n - 1) put(s.frames[one + 1], g); ctx.globalAlpha = 1; // the slow foam goes over from picture to picture
}
// The low sheets before a hull, among the things that stand (js/render.js, sights).
export function sheets(game, left, right, top, bottom, out) {
  const s = sheetOf('surge'); if (!s || !s.sets) return;
  for (const d of falls) { const u = game.time - d.t; if (!d.front || u < 0 || u >= LONG[d.kind] || !game.visibleAt(d.x, d.y)) continue; const [sx, sy] = toScreen(d.x, d.y); if (sx > left && sx < right && sy > top && sy < bottom) out.push({ sx, sy: sy + 1, paint: (ctx) => paint(ctx, s, d, game.time, sx, sy) }); }
}
function drops(R, ctx, game) {
  if (!falls.length) return; const s = sheetOf('surge'), V = R.feats.view; if (!s || !s.sets) { falls.length = 0; return; }
  for (let k = falls.length - 1; k >= 0; k--) if (game.time - falls[k].t >= LONG[falls[k].kind] || game.time < falls[k].t - 1) falls.splice(k, 1);
  for (const lies of [true, false]) for (const d of falls) { // the foam first, then what stands on it
    if (d.front || (d.kind === 'lather') !== lies || game.time < d.t || !game.visibleAt(d.x, d.y)) continue; const [x, y] = toScreen(d.x, d.y); if (V && (x < V.left - 90 || x > V.right + 90 || y < V.top - 60 || y > V.bottom + 90)) continue;
    paint(ctx, s, d, game.time, x, y);
  }
}
